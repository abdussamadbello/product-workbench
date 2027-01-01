# Subscription rules

If a request breaks one of these, stop and ask me.

1. Every stage is on one list, with what it allows. A stage that isn't listed allows nothing.
2. One server function decides access, from the stage and the paid-until date. Every route and job uses it.
3. No access until a payment is confirmed. Starting a checkout changes nothing else.
4. A trial ends by its own date, even if no job runs. One trial for each customer.
5. Only a confirmed payment adds paid time. Scheduled jobs may end a plan, never extend one.
6. A failed payment is its own stage: tell the customer, keep access for the grace period, then end it.
7. Cancelling stops charges at the provider first, then keeps access until the paid date.
8. Every ending goes through one function that clears the plan, limits, dates, seats and scheduled emails.
9. Changing plan changes all its limits. Upgrades wait for payment. Downgrades wait for the paid date.
10. Work dates out from the original day, on a real calendar. Never add 30 days.
11. A message means "go and look". Save the provider's current state, and compare both lists every night.
12. Prices, limits and trial length live in one file. Pages and code read it.

Any change here needs a test with a clock we control, and one where the scheduled job runs with no payment.
