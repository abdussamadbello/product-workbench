# The practice app

A tiny SaaS that sells two plans. It uses Python with nothing to install, a database in memory and a pretend payment company.

- `broken-saas/` has 24 planted bugs, one for each rule in the two skills.
- `fixed-saas/` is the same app with each of them fixed.
- `tests/` has a test for each rule, and a second one for rule M8. They all fail on the first and pass on the second.
- `answers.md` lists the bugs. Don't read it, or let your agent read it, until you've tried.

To practise, copy `broken-saas` somewhere on its own, open it in your AI tool and ask: *"Audit how this app handles payments."*

The app is small so that it's easy to read. It isn't a starting point for a real billing system.
