# Refunds: the back (TRD)

The choices below belong to an imaginary store. Yours will be different.

## Built with

| Choice | We use | Because (which line of the PRD?) |
|---|---|---|
| Language and framework | Python, same as the rest of the store | Nothing in the PRD needs a new one |
| Database | PostgreSQL, same as the rest of the store | It can refuse a second refund for the same order |
| Outside services | The payment company we already use | The money has to go back the way it came |
| Where it runs | The server we already have | Nothing in the PRD needs a new one |

**We decided against:** a separate refunds service, because there would be one more thing to run and nobody has asked for it.

**Do not touch:** the checkout and the existing payment code.

## What we store

- **Refund:** its own reference, the order, the amount, who clicked, its stage, and when each stage changed.
- The amount is a whole number in the smallest unit, such as cents.

## The stages

checking → sent → arrived or failed

- Only a confirmation from the payment company moves a refund to "arrived".
- A failed refund stays on record. Trying again starts a new one.

## The rules

- **Never refund twice:** create and save the reference before contacting the payment company, and use the same one every time we retry.
- **Never refund twice:** the database allows only one refund per order that hasn't failed.
- **Only the owner:** check the person's role on the server, every time. Hiding the button isn't enough.
- **Never say "arrived" too early:** the page shows the stage we have saved, never a guess.

## Outside services

- **Payment company doesn't answer:** keep the refund at "checking" and look it up by its reference. Never send a new one.
- **Payment company says no:** move it to "failed", save the reason, and tell the owner.
- **The same message arrives twice:** the second one changes nothing.

## The proof

- Two clicks at the same moment create one refund.
- With no reply from the payment company, the page shows "checking" and no second refund is sent.
- A staff member who sends the request directly, without the button, is refused.
- The same confirmation arriving twice changes nothing the second time.
