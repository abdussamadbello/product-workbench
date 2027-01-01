# Subscription audit: [product]

[Date] · [commit] · What I read: [folders]. What I couldn't see: [provider settings, production data, ...].

**In short:** [one or two sentences: the biggest risk, and whether customers are affected today].

## Fix these first

1. [Gap, in words a customer would use]
2.
3.

## The stages

[The Mermaid drawing. Mark each gap on its arrow.]

| Stage | Can they use the product? | Until when? | What do they see? | Every way in | Every way out |
|---|---|---|---|---|---|

## Results

| Rule | Result | Proof |
|---|---|---|
| S1 Every stage has an answer | Pass / Gap, proven / Gap, from reading / Can't tell / Doesn't apply | `file:line` or test name |

[All twelve rows.]

## The gaps

### [S5] Plans renew without a payment

- **What happens:** [a short story with real dates]
- **Proof:** `file:line`, and the test that fails
- **Who it may have touched:** [a read-only query that counts them]
- **Fix:** [the smallest change]
- **You need to:** [provider setting, message to customers, a decision]

## Not checked

[Anything that needs a person, a dashboard or a lawyer.]
