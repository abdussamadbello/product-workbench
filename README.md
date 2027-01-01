# The Product Workbench

Tools for building software with AI, from [The Product Workbench](https://theproductworkbench.substack.com) newsletter.

| If you want to... | Use |
|---|---|
| Check how your product handles **money** | [`skills/money-audit`](skills/money-audit) |
| Check how your product handles **subscriptions** | [`skills/subscription-audit`](skills/subscription-audit) |
| Give your AI tool the **rules** before it writes code | [`rules/`](rules) |
| **Plan a feature** on one page, with a PRD and a TRD | [`templates/`](templates) |

## The two audit skills

![How the audit skills work: draw, check, prove, report, you choose, fix](images/01-how-it-works.png)

An agent skill is a folder of instructions that your AI coding tool reads when it needs them. These two turn it into a careful reviewer for the parts of a product that go wrong quietly.

Each skill draws how your product works, checks it against twelve rules, and proves the worst gaps with a failing test. Then it writes a report in plain words and **stops**. It fixes only what you choose, one gap at a time.

### Install

They follow the open [Agent Skills](https://agentskills.io) format, so they work in the tools that support it.

```bash
npx skills add abdussamadbello/product-workbench
```

Or copy the folders from `skills/` into your tool's skills folder. For Claude Code, that's `.claude/skills/` in your project.

### Use

Open your project and say what you're worried about, in your own words:

- "Audit how we handle payments before we launch."
- "A customer paid and didn't get their plan. Find out how that could happen."
- "Check our subscriptions. I think some people still have access after cancelling."

Start with a copy of your project, or a new branch. The skills tell the agent not to touch live payments, real customers or a production database, but an instruction isn't a lock. Don't give it live keys.

### The money rules

![Twelve questions about your money](images/02-money-rules.png)

### The subscription rules

![Twelve questions about your plans](images/03-subscription-rules.png)

## The rules on their own

To stop new mistakes, paste [`rules/money.md`](rules/money.md) and [`rules/subscriptions.md`](rules/subscriptions.md) into the file your AI tool reads at the start of each session, usually `CLAUDE.md` or `AGENTS.md`.

## The practice app

![24 planted bugs, and the tests that catch them](images/08-before-after.png)

[`examples/`](examples) holds a tiny SaaS with 24 planted bugs, one for each rule, and a fixed version beside it. Try a skill on it before you try it on your own product.

```bash
cd examples/tests
APP=broken-saas python3 -m unittest test_money test_subscriptions   # all fail
APP=fixed-saas  python3 -m unittest test_money test_subscriptions   # all pass
```

## What these skills can't do

- They read code. They can't see your payment company's settings, your bank or your live data, and the report says so.
- A clean report isn't a guarantee. Ask an engineer to look before you handle serious money.
- They aren't legal, tax or accounting advice.

## The one-page feature plan

1. **Check whether you need a page.** You do if a mistake would be hard to notice and hard to undo.
2. **Find the gaps** with [prompt 1](prompts/1-find-the-gaps.md).
3. **Write the front:** [`templates/prd.md`](templates/prd.md), what to build and why.
4. **Choose the tools** with [prompt 2](prompts/2-choose-the-tools.md).
5. **Write the back:** [`templates/trd.md`](templates/trd.md), how it must work underneath.
6. **Build** in a new session, giving the AI only those two files.
7. **Check** with [prompt 3](prompts/3-check-the-work.md), then try it yourself.

There's a filled-in example in [`examples/refunds/`](examples/refunds).

## Found a mistake, or a rule we missed?

Open an issue. The best ones come with a short story of what went wrong.

## Licence

[MIT](LICENSE). Use it, change it and share it. Keep the copyright notice.
