# Money audit: [product]

[Date] · [commit] · What I read: [folders]. What I couldn't see: [dashboard settings, production data, ...].

**In short:** [one or two sentences: the biggest risk, and whether money or customers are affected today].

## Fix these first

1. [Gap, in words a customer would use]
2.
3.

## Where the money goes

[The Mermaid drawing. Mark each gap on its arrow.]

## Results

| Rule | Result | Proof |
|---|---|---|
| M1 Exact numbers | Pass / Gap, proven / Gap, from reading / Can't tell / Doesn't apply | `file:line` or test name |

[All twelve rows.]

## The gaps

### [M8] A customer can get double credits

- **What happens:** [a short story with real amounts]
- **Proof:** `file:line`, and the test that fails
- **Who it may have touched:** [since when; a read-only query that counts them]
- **Fix:** [the smallest change]
- **You need to:** [migration, provider setting, repairing old records]

## Not checked

[Anything that needs a person, a dashboard, an accountant or a lawyer.]
