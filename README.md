# TestWise

**"Test what matters. Skip what doesn't. Prove the difference."**

TestWise is a portable, open-source [Agent Skill](https://agentskills.io) that teaches AI coding agents how to make sound, risk-based testing decisions. Instead of blindly running entire test suites, writing tautological unit tests, or launching unnecessary end-to-end (E2E) runs, an agent using TestWise selects the **minimum sufficient verification strategy** based on change impact, risk, existing coverage, and execution cost—without ever skipping critical safety checks.

---

## The Problem

AI coding agents frequently waste time, compute, and context tokens on low-value testing activity:

- Writing tautological tests that restate the implementation.
- Duplicating assertions already covered by existing behavioral tests.
- Re-running the entire test suite after trivial or unrelated edits.
- Reaching for expensive E2E or UI tests when static checks or targeted unit tests suffice.
- Mocking so heavily that tests pass while real integration boundaries fail.
- Generating tests without a concrete failure hypothesis.

Conversely, naive "skip tests to go fast" heuristics are dangerous: they miss critical regressions in authentication, authorization, data integrity, and cross-layer workflows.

## Core Philosophy

TestWise is **not** a replacement for testing frameworks (`pytest`, `unittest`, `node:test`, Playwright, etc.). It is a **decision-making methodology** governed by one question:

> *"Does this test provide meaningful additional evidence that the software works?"*

1. **Safety over optimization** — Never skip essential checks for security, auth, authorization, data integrity, destructive operations, financial logic, or public API contracts.
2. **Lowest sufficient level** — Prefer static verification (L1) -> targeted unit/regression tests (L2) -> integration tests (L3) -> E2E workflows (L4).
3. **Inspect before generating** — Check existing tests, coverage quality, and recent valid ledger evidence before writing or running anything.
4. **Justified E2E** — Require an explicit 8-field justification for E2E workflows so browser/cross-layer tests are run when they add unique evidence, not out of habit.
5. **Honest reporting** — Report exact commands, exit codes, and `BLOCKED` environments without fabricating confidence.

## Repository Structure

```text
testwise/
├── SKILL.md              # Concise Agent Skill entry point (progressive disclosure)
├── references/           # Detailed policies loaded on demand
├── templates/            # Reusable test-plan, evidence-ledger, and report templates
├── examples/             # Worked decision examples across risk levels
├── docs/                 # Architecture, methodology, and research documentation
├── scripts/              # Zero-dependency Python 3.9+ validators and evaluator
└── tests/                # Structural and behavioral validation tests
```

*(Empirical benchmark scenarios, disposable fixture validations, and measured three-way comparison results will be published in subsequent milestones—no synthetic or placeholder metrics are claimed here.)*

## Validation

Run the structural and link checks using Python 3.9+ (standard library only):

```bash
python scripts/validate_skill.py .
python scripts/validate_links.py .
python -m unittest discover -s tests/structural -v
```

## License

MIT License — see [LICENSE](LICENSE).
