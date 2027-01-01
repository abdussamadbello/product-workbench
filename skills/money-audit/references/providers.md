# What the providers say

Facts read on 31 December 2026 and 1 January 2027. They change, so open the page before you rely on one.

| | Stripe | Paystack | Flutterwave |
|---|---|---|---|
| **Amounts** | Smallest unit: 1000 is 10 USD | Check the API page for the call you use | Main unit in the v3 checkout: naira, not kobo. Check your version |
| **Signature** | `Stripe-Signature`, checked on the raw body | `Paystack-Signature` with a timestamp, on the raw body. The older `x-paystack-signature` has no timestamp | The secret you set, sent in `verif-hash` |
| **If you don't answer 200** | Retries for up to 3 days | Live: every 3 minutes for 4 tries, then hourly for 72 hours | If retries are switched on: 3 more tries, 30 minutes apart |
| **How long it waits** | Answer before doing slow work | Answer before doing slow work | 60 seconds |
| **Same event twice** | Yes, it can happen | Yes. Sending again isn't protected | Plan for it: retries make it possible |
| **Before giving anything** | Check the payment is paid and matches the order | Verify, then match the order | Verify, then match status, amount, currency and `tx_ref` |

## Stripe details worth knowing

- **Idempotency keys** work on `POST` requests. Reusing one with different details gives an error. They can be removed once they're at least 24 hours old in API v1; API v2 uses a 30-day window.
- **Two events for one thing.** Stripe says to use the object's ID together with the event type to spot these.
- **Order.** Don't assume events arrive in the order things happened. Fetch the current object.
- **Recovery.** You can list undelivered events from the last 30 days.
- **Special currencies.** ISK and UGX have no decimals, but are sent as if they had two (5 UGX is `500`). HUF and TWD payouts must be divisible by 100.
- **Minimum charge.** There is one for each currency, for example 0.50 USD. A small top-up or a last part-payment can fall below it.
- Stripe publishes its own agent skills for building an integration. This skill checks what you've built.

## Sources

- Stripe: [currencies](https://docs.stripe.com/currencies), [idempotent requests](https://docs.stripe.com/api/idempotent_requests), [advanced error handling](https://docs.stripe.com/error-low-level), [webhook endpoints](https://docs.stripe.com/events/manage-webhook-endpoints), [agent skills](https://docs.stripe.com/skills.md)
- Paystack: [webhooks](https://paystack.com/docs/payments/webhooks/)
- Flutterwave: [webhooks](https://developer.flutterwave.com/docs/webhooks)
- OWASP: [Third-party payment gateway cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html)
- PostgreSQL: [monetary types](https://www.postgresql.org/docs/18/datatype-money.html), [numeric types](https://www.postgresql.org/docs/17/datatype-numeric.html)
- CVE-2026-4547: [SentinelOne summary](https://www.sentinelone.com/vulnerability-database/cve-2026-4547/)
