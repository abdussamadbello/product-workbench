# The 24 planted bugs

| Rule | File in `broken-saas` | What's wrong |
|---|---|---|
| M1 | `money.py`, `db.py` | Amounts go through a float: 19.99 becomes 1998 |
| M2 | `money.py` | Showing a payment divides the stored amount by 100 |
| M3 | `money.py` | Every currency is treated as having two decimals |
| M4 | `money.py` | 1000 split three ways gives 999 |
| M5 | `checkout.py` | The browser can send its own amount |
| M6 | `webhooks.py` | The payment is never checked with the payment company |
| M7 | `webhooks.py` | The signature is accepted as an argument and never looked at |
| M8 | `webhooks.py` | The same message adds credits every time |
| M9 | `refunds.py` | A retry after no reply sends a second refund |
| M10 | `jobs.py` | Nothing asks about pending payments |
| M11 | `refunds.py` | Credits stay after a refund, and you can refund more than was paid |
| M12 | `reports.py` | Revenue counts failed payments and mixes currencies |
| S1 | `subscriptions.py` | Any stage except "ended" gets in |
| S2 | `subscriptions.py` | Access never looks at the date |
| S3 | `checkout.py` | The plan is active as soon as checkout starts |
| S4 | `subscriptions.py` | You can start a trial again and again |
| S5 | `jobs.py` | The nightly job adds a month without a payment |
| S6 | `subscriptions.py` | One failed card ends the plan |
| S7 | `subscriptions.py` | Cancelling ends access at once, and the payment company keeps charging |
| S8 | `jobs.py` | Ending leaves the plan, seats and date behind |
| S9 | `subscriptions.py` | A downgrade keeps the old number of seats |
| S10 | `subscriptions.py` | A month is always 30 days |
| S11 | `webhooks.py` | An old message can bring an ended plan back |
| S12 | `pages.py` | The page promises 14 days and $49. The code gives 7 days and charges $50 |
