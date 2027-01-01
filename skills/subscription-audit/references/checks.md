# The twelve subscription rules

Each rule has the same five parts: why it matters, where to look, what a gap looks like, how to prove it, how to fix it.

Contents: [S1](#s1-every-stage-has-an-answer) · [S2](#s2-access-follows-paid-time) · [S3](#s3-nothing-before-payment) · [S4](#s4-trials-end-once) · [S5](#s5-no-payment-no-new-month) · [S6](#s6-a-failed-card-isnt-goodbye) · [S7](#s7-cancelling-works) · [S8](#s8-one-ending-for-every-road) · [S9](#s9-a-new-plan-brings-its-own-limits) · [S10](#s10-real-calendar-dates) · [S11](#s11-in-step-with-the-provider) · [S12](#s12-one-promise)

## S1. Every stage has an answer

**Why.** A subscription isn't on or off. Stripe alone has eight stages.

**Look at** the status type, every comparison with a status, and how provider stages are turned into yours.

**Gap.** Access is "anything except ended", so a new or unexpected stage gets in. Two facts share one status, such as "paid" and "delivered". Different files use different lists.

**Prove.** Set a stage the code doesn't know. Can they get in?

**Fix.** List the stages that allow access. Everything else is refused. Keep the list in one place, and add a rule in the database so that no other value can be saved.

## S2. Access follows paid time

**Why.** A status can go stale. A date runs out by itself.

**Look at** middleware, guards, API routes, background work, and any place the plan is stored in a token or the browser.

**Gap.** Only the screen hides paid features. The API doesn't check. Access looks at the status and never at the date. A plan saved at sign-in is trusted for weeks.

**Prove.** Move the clock past the paid date without running any job. Then call the paid API directly.

**Fix.** One server function answers "can they use it?", from the stage and the paid-until date. Every route and job asks it.

## S3. Nothing before payment

**Why.** Starting a checkout isn't paying.

**Look at** the checkout handler, "created" events, and bank debits that confirm days later.

**Gap.** The plan is switched on when the checkout opens, when a subscription is created, or when the return page loads. An unpaid attempt replaces a plan that was already active.

**Prove.** Start a checkout and close the tab. Then do it as a customer who already has a plan.

**Fix.** Start as "incomplete", with no access. Switch on only after the payment is confirmed (see money-audit, M6). For slow payment methods, decide on purpose whether to wait.

## S4. Trials end, once

**Why.** A trial that never ends is a free plan.

**Look at** where the trial length lives, the job that ends it, and what stops a second one.

**Gap.** Only a job ends trials, and nobody would notice if the job stopped. The same person can start again. There's no warning before the first charge.

**Prove.** Move the clock past the end without running the job. Start a second trial.

**Fix.** Access checks the trial's end date itself. Remember that the trial was used, on the company and not only the login. Warn people before charging them. Stripe sends its own reminder event three days before.

## S5. No payment, no new month

**Why.** This is the quiet one. A nightly job sees that the month has ended, sets the next date and resets the limits. Nobody asked whether any money arrived.

**Look at** every line that writes the period end or paid-until date, and every job that resets usage.

**Gap.** A clock moves the date instead of a payment. The job assumes the provider charged the customer. Customers who pay by bank transfer, or whose charges were never set up, renew free for ever.

**Prove.** Take an active customer past their date. Run the nightly job with no payment. Did the date move?

**Fix.** Only a confirmed payment adds time, in one function. The nightly job may end plans, but never extend them. To find people already affected, compare active plans with the date of the last successful payment.

## S6. A failed card isn't goodbye

**Why.** Cards expire, and many of those people still want your product. Paddle and Recurly both put failed payments at 20 to 40% of all subscription churn. Both sell tools that fix it, so treat the range as a guide.

**Look at** the payment-failed handler, emails, retries, and the end of the grace period.

**Gap.** Access ends on the first failure. Or the opposite: a failed customer keeps access for ever, because nothing moves them on. Nobody tells the customer. A new card doesn't retry the old bill.

**Prove.** Fail a payment, then check access on day 1, on the last day of grace, and the day after.

**Fix.** Make "payment failed" a stage of its own, with an end date. Tell the customer what happened and how to fix it. Let the provider retry. End it when the retries run out, and decide what the provider does then: by default a subscription can sit in "past due". Some failures, such as a stolen card, can't be retried without a new card.

## S7. Cancelling works

**Why.** Charging somebody who cancelled is the fastest way to a dispute. In many places it's also against the law.

**Look at** the cancel button, the call to the provider, account deletion, and the page after cancelling.

**Gap.** Our record says cancelled and the provider keeps charging. Access stops at once although the month is paid for. Deleting an account leaves the subscription running. Cancelling means writing an email. Changing your mind doesn't work.

**Prove.** Cancel, then check the provider's side, access before the paid date, and access after it. Then delete an account that has a live plan.

**Fix.** Cancel at the provider first, and save only when that worked. Keep access until the paid date and show that date. Let people undo it. Make leaving as easy as joining. See [lifecycle.md](lifecycle.md) for the law.

## S8. One ending for every road

**Why.** Plans end in several ways: cancelled, unpaid, trial over, refunded, ended by staff. Each way needs the same clean-up.

**Look at** every line that sets an ended or downgraded stage, and compare what each one changes.

**Gap.** One road clears the limits but not the dates. Another forgets extra seats, unused credits, API keys, scheduled emails or the provider's ID. A plan set up by hand has no ending at all.

**Prove.** End the same account by each road and compare every field afterwards.

**Fix.** One `end_subscription` function that every road calls. List what it must clear. Decide what people keep: usually they can still read and export their data. Give every plan set up by hand an end date.

*Seen in real life: a design of more than 400 lines said to set the billing dates when a plan starts. It didn't mention them when a plan ends, so they stayed.*

## S9. A new plan brings its own limits

**Why.** Changing plan is ending one and starting another, in the middle of a month.

**Look at** upgrade and downgrade code, seats, usage limits, and who works out the difference.

**Gap.** The plan's name changes and its limits don't. An upgrade gives access before the extra is paid. A downgrade takes away time already paid for. Ten people are left on a two-person plan and nothing says what happens.

**Prove.** Upgrade and downgrade halfway through a month. Check limits, charges and credit each time.

**Fix.** Read limits from the plan, or copy all of them together. Upgrade when the payment is confirmed. Downgrade at the end of the paid period. Let the provider work out the difference if it can. Never delete somebody's data to fit a smaller plan; stop new additions instead.

## S10. Real calendar dates

**Why.** A month isn't 30 days. Twelve times 30 is 360, so a "monthly" customer is billed early and your dates drift.

**Look at** `days=30`, `days=365`, time zones, and how the next date is worked out.

**Gap.** Thirty-day months. A plan bought on the 31st moves to the 28th in February and stays there. The server's midnight isn't the customer's.

**Prove.** Renew from 31 January three times: 28 February, 31 March, 30 April. Try 29 February for a yearly plan.

**Fix.** Use the provider's dates when there is a provider. Otherwise remember the original day and work every date out from it. Store times in UTC and show the customer's own date.

## S11. In step with the provider

**Why.** Your database holds a copy of the truth. Copies drift.

**Look at** update handlers, which events are switched on, and any job that compares the two sides.

**Gap.** An old message overwrites a new one. Changes made in the provider's dashboard never arrive. Nothing compares the two lists.

**Prove.** Deliver "ended", then an older "active". Then change a plan at the provider and send no message.

**Fix.** When a message arrives, ask the provider for the state as it is now and save that. Every night, compare the two lists and report the differences. Check before you let a job correct them by itself.

## S12. One promise

**Why.** Nobody writes a bug here. Somebody changes a number in one place.

**Look at** the pricing page, sign-up steps, emails, help pages, blog posts, plan settings, and the provider's price list.

**Gap.** The code gives a 7-day trial and the page says 14. A limit is enforced that the page doesn't mention. A price rise reaches old customers without warning.

**Prove.** Search every mention of each price, limit and trial length, and compare.

**Fix.** One file holds the plans and every page reads it. Where that isn't possible, such as a separate marketing site, add a test that compares them. Keep old prices as their own plans.

*Seen in real life: a trial of 7 days, described as 14 on the home page, the pricing page, the sign-up steps, a checklist and two blog posts.*
