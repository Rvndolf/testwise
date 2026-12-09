# Contributing to TestWise

Thank you for contributing to TestWise. TestWise is a portable AI agent skill and decision-making methodology for risk-based test selection.

## Guiding Principle

> "Test what matters. Skip what doesn't. Prove the difference."

Every contribution must preserve the **Critical Test Recall safety gate**: no optimization, refactor, or heuristic may cause TestWise to skip required checks for security, authentication, authorization, data integrity, destructive operations, financial logic, or public API contracts.

## What You Can Contribute

1. **Benchmark Scenarios (`benchmarks/scenarios/` & `benchmarks/expected-decisions/`)**
   - Add realistic software change scenarios with independent expected decisions.
   - Include concrete failure modes, candidate tests across levels L1–L4, and clear rationale.
2. **References & Examples (`references/`, `examples/`)**
   - Clarify edge cases in risk modeling, E2E selection, anti-pattern detection, or token/execution efficiency.
   - Keep `SKILL.md` concise; place detailed policies in `references/`.
3. **Validation & Evaluation Scripts (`scripts/`, `tests/`)**
   - Standard-library Python 3.9+ only. Keep scripts deterministic, portable, and covered by `unittest` tests.
4. **Compatibility & Installation Notes**
   - Only document agent skill paths and behaviors that have been directly verified.

## Local Validation

Before opening a pull request, run all available checks from the repository root:

```bash
python scripts/validate_skill.py .
python scripts/validate_links.py .
python -m unittest discover -s tests/structural -v
python scripts/validate_benchmarks.py benchmarks --min-scenarios 24 --min-holdout 4
```

When changing `SKILL.md` or top-level layout, also verify Agent Skills CLI discovery (see [README.md](README.md) for full installation instructions):

```bash
npx skills add . --list
```

## Commit Conventions

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` new methodology rule, validator feature, or benchmark capability
- `docs:` documentation, examples, or research updates
- `test:` new benchmark scenarios, fixtures, or structural/regression tests
- `fix:` bug fixes in scripts, links, or decision rules
- `chore:` maintenance, ignores, or release prep

## Pull Request Checklist

- [ ] `SKILL.md` remains within progressive-disclosure limits (`<= 250` lines, `<= 15,000` bytes).
- [ ] All relative Markdown links resolve (`validate_links.py` exits 0).
- [ ] No machine-specific paths, credentials, or fabricated metrics.
- [ ] Critical Test Recall safety gate remains 100% intact.
