# Stages, events and the law

Facts read on 31 December 2026 and 1 January 2027. They change, so open the page before you rely on one.

## Stripe's eight stages, and a sensible answer for each

| Stripe stage | What it means | Access |
|---|---|---|
| `incomplete` | The first payment isn't done. They have 23 hours | No |
| `incomplete_expired` | They didn't pay in time. Start a new subscription | No |
| `trialing` | In a trial | Yes, until the trial ends |
| `active` | In good standing. Older bills may still be unpaid | Yes |
| `past_due` | The latest bill failed or wasn't tried | Yes, for a grace period you choose |
| `unpaid` | Retries are over, if you chose this outcome | No |
| `canceled` | Finished. It can't be restarted, only replaced | No |
| `paused` | The trial ended with no card, if you chose this outcome | Your choice. Usually no |

Things people miss:

- **Cancelling at the end of the period** leaves the stage as `active` until then. Look at the cancel flag too.
- **What happens after the last retry** is a dashboard setting. A subscription can stay `past_due` if you don't choose.
- **Retries.** New accounts get up to 8 within 2 weeks. Some failures, such as a stolen card, aren't retried without a new card.
- **Bank debits** can make a subscription `active` before the money arrives.
- **A bill that can't be finalised** leaves the subscription active while nothing is collected.

## Events to handle

| What happened | Stripe | Paystack |
|---|---|---|
| A bill was paid | `invoice.paid`, then check the subscription is active | `charge.success`; `invoice.update` |
| A payment failed | `invoice.payment_failed` | `invoice.payment_failed` |
| Something changed | `customer.subscription.updated` | `subscription.not_renew` |
| It ended | `customer.subscription.deleted` | `subscription.disable` |
| A trial is about to end | `customer.subscription.trial_will_end`, 3 days before | (none listed) |
| A card is about to expire | (see Stripe's card tools) | `subscription.expiring_cards`, monthly |
| Money went back | `charge.refunded`, `charge.dispute.created` | Check the current event list |

For other providers, fill in the same table from their docs. An empty row is a question to answer, not a detail to skip.

## The law on cancelling

This isn't legal advice, and it changes often. Use it to know which questions to ask a lawyer where your customers live.

- **European Union.** Since 19 June 2026, most online consumer contracts that have a right of withdrawal need a clear withdrawal button, a confirmation step and a receipt. This is the 14-day right to change your mind, which is separate from your normal cancel button.
- **United States.** The federal "click to cancel" rule was thrown out by a court in July 2025 and never took effect. In March 2026 the regulator asked for views on a new one. An older federal law (ROSCA) and many state laws still require clear terms, real consent and a simple way to cancel. New York City's own rule took effect on 1 October 2026.
- **United Kingdom.** New subscription rules are planned. Check whether they have started.

Whatever the law says where you are, leaving should be as easy as joining.

## Sources

- Stripe: [how subscriptions work](https://docs.stripe.com/billing/subscriptions/overview), [subscription webhooks](https://docs.stripe.com/billing/subscriptions/webhooks.md), [payment retries](https://docs.stripe.com/billing/revenue-recovery/smart-retries.md), [billing dates](https://docs.stripe.com/billing/subscriptions/billing-cycle), [prorations](https://docs.stripe.com/billing/subscriptions/prorations)
- Paystack: [webhooks](https://paystack.com/docs/payments/webhooks/)
- Failed payments and churn: [Recurly, April 2026](https://recurly.com/blog/failed-payment-recovery-data-based-strategy/), [Paddle](https://www.paddle.com/blog/failed-payments-chargebacks-fltr)
- Law, read in summary: [Chargebee's tracker](https://www.chargebee.com/resources/guides/click-to-cancel-compliance-hub/), [BCLP on the US rule](https://www.bclplaw.com/en-US/events-insights-news/im-not-dead-yet-is-the-demise-of-the-ftcs-click-to-cancel-exaggerated.html)
