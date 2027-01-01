# Refunds: the front (PRD)

An online store with an owner and a few staff.

## Outcome

The store owner can send a customer's money back, and nobody is ever paid back twice.

## Not in this version

- Refunding part of an order.
- Refunding many orders at once.

## Must never happen

- An order is refunded twice, even after a double click or a slow page.
- Anyone except the owner sends a refund.
- We say the money has arrived when it has only been sent.

## When it goes wrong

- No reply from the payment company: show "checking", and find out what happened before trying again.
- The refund fails: mark the order as paid again, and tell the owner.
- Not enough money in the account: say so, and stop.
- The payment is too old to refund: say so, and ask the owner to contact the customer.

## Must be connected to

- The order page
- The customer's email
- The staff permissions
- The activity log

## Done means

- There is a test for every line above.
- A person has tried to get two refunds and failed.
