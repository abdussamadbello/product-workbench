# The twelve money rules

Each rule has the same five parts: why it matters, where to look, what a gap looks like, how to prove it, how to fix it.

Contents: [M1](#m1-exact-numbers) · [M2](#m2-one-unit-converted-once) · [M3](#m3-each-currencys-decimals) · [M4](#m4-parts-add-up) · [M5](#m5-the-server-sets-the-price) · [M6](#m6-ask-before-you-believe) · [M7](#m7-genuine-messages-only) · [M8](#m8-once-means-once) · [M9](#m9-safe-to-try-again) · [M10](#m10-nothing-gets-lost) · [M11](#m11-money-back-undoes-what-it-bought) · [M12](#m12-totals-and-a-trail)

## M1. Exact numbers

**Why.** Computers store many decimal fractions approximately. In Python, `int(19.99 * 100)` is 1998. PostgreSQL's own manual says floating point shouldn't be used for money.

**Look at** column types, `float`, `double`, `real`, `parseFloat`, `Number(`, `toFixed`, and anything that multiplies by 100.

**Gap.** A money column or calculation uses floating point. An integer column may overflow: a 32-bit one stops near 21 million in a two-decimal currency.

**Prove.** Convert 19.99, 1.15 and 0.29 to the smallest unit and compare.

**Fix.** Store whole numbers in the smallest unit (64-bit), or an exact decimal type. Keep the currency beside every amount. Parse text straight into a decimal, never through a float.

## M2. One unit, converted once

**Why.** Some providers want cents and some want dollars. Every place an amount leaves the database can be wrong by 100.

**Look at** every `* 100` and `/ 100`, model getters, serializers, templates, emails, exports, and each provider call.

**Gap.** Conversion happens in many places, twice on one path, or not at all on another. Worst of all, code that prepares an amount for display changes the record itself, which then gets saved.

**Prove.** Read the same record twice and compare. Then follow one known amount to every exit: screen, provider, invoice, export, email.

**Fix.** Keep one shared conversion function. Convert a copy, at the edge. Put the unit in the name, such as `amount_cents`. List every exit in the drawing, because a rule protects only the exits you remember.

*Seen in real life: a display helper divided the stored amount by 100 on every read. Later, one forgotten exit would have sent 274,125 to the checkout as 27,412,500.*

## M3. Each currency's decimals

**Why.** Yen has no decimals. Kuwaiti dinar has three. Providers also have their own exceptions, so the ISO list isn't enough.

**Look at** hard-coded 100s, currency settings, formatting, and minimum charges.

**Gap.** The code assumes two decimals everywhere, or accepts any currency code without knowing its decimals.

**Prove.** Convert 500 JPY and 1.234 KWD.

**Fix.** Keep a small table of the currencies you accept and refuse the rest. Check each one in the provider's list. If you sell in one two-decimal currency only, mark this "doesn't apply yet" and say so.

## M4. Parts add up

**Why.** Ten split three ways isn't 3.33 three times. Tax rounded on each line can differ from tax rounded on the total.

**Look at** `round`, tax, discounts, coupons, shared payments, commission, and credit for part of a month.

**Gap.** The parts are rounded separately and nobody checks the sum. The screen and the invoice round differently.

**Prove.** Split 1000 into 3 and 7. Add up the lines of an invoice with an awkward tax rate.

**Fix.** Round once, in one agreed place, with one agreed method. Give leftover units to named parts. Store the total and the parts, and refuse to save them if they disagree. Tax rules vary by country, so ask an accountant which method applies.

## M5. The server sets the price

**Why.** Anything the browser sends can be changed. This is a common gap in real starter kits: CVE-2026-4547 describes a Stripe starter template that accepted a changed price ID.

**Look at** checkout handlers and every field they take from the request: amount, price ID, currency, discount, quantity, plan, user ID.

**Gap.** An amount from the request reaches the provider. A price ID from the request is used without checking that it's on sale, and to this customer. Quantity can be negative or zero.

**Prove.** Ask for the expensive plan with an amount of 1, and with another product's price ID.

**Fix.** Accept a plan name only. Look up the price, currency and limits on the server. Allow-list price IDs. Work out discounts on the server.

## M6. Ask before you believe

**Why.** A success page proves only that somebody opened a success page. A message proves only that a message was sent.

**Look at** the return page, the webhook handler, and the line that gives the customer something.

**Gap.** Value is given because of a query string, or because the status says "successful", without comparing the amount and currency. A payment for one order or customer is accepted for another.

**Prove.** Pay 1 for a 1,000 order, with the right reference. Then reuse one customer's transaction on another customer's return page.

**Fix.** Ask the provider from your server. Match status, amount, currency, reference and customer against your own record. If they don't match, hold it for a person to look at. Do this **before** changing anything, not after.

## M7. Genuine messages only

**Why.** A webhook address is public. Anyone who finds it can post to it.

**Look at** the webhook route, signature checks, body parsing, and how test and live keys are chosen.

**Gap.** No signature check, or one that's skipped when the secret is missing. The body is parsed before it's checked, so the signature never matches and somebody switched the check off. Test events work in live.

**Prove.** Post a correct body with no signature, then with a wrong one. Start the app with no secret set: it should refuse, not allow.

**Fix.** Check the signature on the raw body, using the provider's library where there is one. Refuse when the secret is missing. Keep test and live keys, addresses and data apart, and have live refuse to start with a test key.

## M8. Once means once

**Why.** Providers say plainly that the same event can arrive more than once. The return page and the webhook can also arrive together.

**Look at** every place that adds credits, switches on a plan, sends an email or creates an invoice after a payment.

**Gap.** There's no check at all. Or the code reads "not handled yet", does the work, and then marks it handled: two copies can both read before either writes.

**Prove.** Handle the same payment twice in a row. Then do it from two connections at once.

**Fix.** Let the database decide. Claim the payment in one step, `UPDATE payments SET status = 'paid' WHERE id = ? AND status = 'pending'`, and carry on only if one row changed. Do the claim and the giving in one transaction. Add a unique rule on the event or payment reference. Stripe notes that two different events can describe the same thing, so protect the payment and not only the event ID.

## M9. Safe to try again

**Why.** When a request gets no reply, you don't know whether it worked.

**Look at** every call that creates a charge, refund, payout or transfer, plus retry settings in HTTP clients and job queues.

**Gap.** No idempotency key, or a new one made on each try. The record is saved after the call, so a crash leaves no trace. A background job retries the whole function.

**Prove.** Have the fake provider do the refund and then time out. Retry. Count the refunds.

**Fix.** Create and save your own reference first. Send it as the idempotency key and reuse it on every try. Show "checking" until you know. If the provider has no such key, look the payment up by your reference before trying again. Keys expire (Stripe's may be removed after 24 hours), so look up old ones instead of resending.

## M10. Nothing gets lost

**Why.** Webhooks stop arriving: a server is down, an address changed, retries ran out. The customer has paid and your product doesn't know.

**Look at** scheduled jobs, pending payments, and what happens when the handler fails.

**Gap.** The webhook is the only way to find out. There's a return page too, but customers close tabs. The handler answers "OK" and then fails, so the provider never tries again.

**Prove.** Pay and send no message at all. Run the scheduled jobs. Is the customer's plan on?

**Fix.** Run a job every few minutes that asks the provider about anything still pending. Send it through the same code as the webhook. Once a day, compare the provider's list of successful payments with yours. Save an event before you answer "OK". Alert a person when something has been pending too long.

## M11. Money back undoes what it bought

**Why.** A refund that leaves the credits behind is free credit.

**Look at** refund code, refund and dispute events, and credit or licence changes.

**Gap.** Refunds made in the provider's dashboard never reach the product. More can be refunded than was paid. Credits, access or commission stay. Nobody handles disputes.

**Prove.** Refund in full and check the balance. Refund twice. Refund part.

**Fix.** Cap the total at what was paid. Undo in proportion. Decide what happens if the credits are already spent, and write it down. Handle refund and dispute events from the provider. Record who did it and why.

## M12. Totals and a trail

**Why.** A wrong total shows no error, and people make decisions from it.

**Look at** every `SUM`, dashboards, exports, tax reports, and code that changes a balance.

**Gap.** Failed, pending, test or refunded payments are counted. Currencies are added together. Two pages define revenue differently. A balance changes with no record of why.

**Prove.** Add one failed, one refunded and one foreign-currency payment. Does the total move?

**Fix.** Define each number once and have every report use it. Keep currencies apart. Keep a list of changes that's only ever added to (amount, reason, reference, who, when), and check that it adds up to the balance.
