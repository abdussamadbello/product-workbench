# Money rules

If a request breaks one of these, stop and ask me.

1. Store money as whole numbers in the smallest unit, with the currency beside it. Never use floats.
2. Convert once, as the amount leaves the system. Never change the stored amount to display it.
3. Accept only currencies on our list. Don't assume two decimals.
4. Round once, in the shared function. Parts must add up to the total.
5. The browser sends a plan name. The server decides the price, currency and discount.
6. Before giving anything, ask the payment company, then match status, amount, currency, reference and customer.
7. Check every webhook signature on the raw body. Refuse if the secret is missing. Keep test and live apart.
8. Claim a payment in one database step before acting on it. Webhook, return page and scheduled check use the same code.
9. Save our own reference before we charge or refund. Reuse it on every retry. No reply means "checking", not "failed".
10. A scheduled job asks about anything still pending. Nothing relies on one message arriving.
11. Refunds can't exceed what was paid, and they take back what was bought. Handle disputes too.
12. Revenue means successful payments less refunds, for each currency. Every balance change has a reason and a reference.

Every rule that a change touches needs a test: twice, late, never, and the wrong amount.
