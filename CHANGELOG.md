# Changelog

All notable changes to TestWise will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Verified `npx skills` (`vercel-labs/skills`) installation, listing, update, and removal documentation in `README.md` for Antigravity, Claude Code, Codex, OpenCode, Gemini CLI, Cursor, and GitHub Copilot.
- Six-step installation verification guide (with copyable agent discovery prompt) and installation troubleshooting section in `README.md` and `docs/troubleshooting.md`.

### Fixed
- Corrected documented global skill paths for OpenCode (`~/.agents/skills/` canonical), Gemini CLI (`~/.gemini/skills/`), and Cursor (`~/.cursor/skills/`) to match `skills` v1.10.1 behavior.

## [0.1.0] - 2026-12-09

### Added
- Core `SKILL.md` conforming to the open Agent Skills specification, with 5-stage/15-step decision workflow, `TRIVIAL` fast-path, L1–L4 hierarchy, 6 test classifications, and 8-field E2E Decision Gate.
- Six on-demand reference guides (`references/`) and three reusable templates (`templates/`), plus five worked decision examples (`examples/`).
- Primary-source research analysis of `RinDig/icm-architect` (`docs/icm-architect-analysis.md`) and full methodology/architecture/validation/limitations docs (`docs/`).
- Python 3.9+ standard-library validators and benchmark evaluator (`scripts/validate_skill.py`, `validate_links.py`, `validate_benchmarks.py`, `evaluate_results.py`).
- 26-scenario independent benchmark suite (`22` core + `4` holdout) with three-way policy comparison (`benchmarks/`).
- Three disposable multi-layer fixture apps (`fixture-a-utils-app`, `fixture-b-api-db`, `fixture-c-fullstack-app`) and controlled 6-defect harness (`manage_fixtures.py`).
- Five `unittest` suites (`structural`, `decision-quality`, `e2e-selection`, `anti-patterns`, `regression`).
- Live Antigravity (`agy -p`) skill-in-use evaluation (`11/11` PASS, `6/6` defects caught), paired No-Skill Control comparison (`4/4` vs. `2/4`), Layer D cold-start validation (`L12`), and independent external-model audit (`claude-sonnet-5-5-medium`).
