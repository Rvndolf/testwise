# TestWise Philosophy

AI coding agents do not struggle to generate tests—they struggle to exercise **judgment** about which tests are worth writing and running.

Without a decision framework, agents default to two costly extremes:
1. **Over-testing:** Generating tautological unit tests, duplicating assertions, running full suites on trivial edits, and reaching for slow E2E tests when static checks suffice.
2. **Naive under-testing:** Skipping slow integration or security tests under prompt urgency, or trusting heavily mocked unit tests that pass while real boundaries break.

TestWise resolves this tension with one governing rule:

> **"Does this test provide meaningful additional evidence that the software works?"**

See [SKILL.md](../SKILL.md) for the 8 non-negotiable principles and [references/anti-patterns.md](../references/anti-patterns.md) for the specific failure modes TestWise rejects.
