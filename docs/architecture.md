# TestWise Architecture

TestWise is structured as a portable [Agent Skills](https://agentskills.io) package inspired by the progressive-disclosure architecture of `RinDig/icm-architect` (see [icm-architect-analysis.md](icm-architect-analysis.md)).

## 1. Progressive Disclosure Budget

- **`SKILL.md` (Entry Point):** Kept concise (`<= 250` lines, `<= 15,000` bytes) so an agent can load the full 5-stage decision workflow without exhausting context.
- **`references/` (On-Demand Policy):** Detailed rubrics (`risk-model.md`, `e2e-selection.md`, `test-value.md`, `anti-patterns.md`, `execution-efficiency.md`, `reporting.md`) loaded only when the active stage requires them.
- **`templates/` (Structured Output):** Copyable starters (`test-plan.md`, `evidence-ledger.md`, `validation-report.md`).
- **`scripts/` (Deterministic Tooling):** Zero-dependency Python 3.9+ standard-library validators and benchmark evaluator.

## 2. Four-Layer Validation Model

TestWise separates validation into four distinct layers so structural cleanliness never masquerades as behavioral correctness:

1. **Layer A — Structural Validation:** Automated checks for Agent Skills metadata, link integrity, progressive-disclosure budgets, and benchmark schemas.
2. **Layer B — Decision Validation:** Independent 24+ scenario benchmark suite comparing Broad, Naive Minimal, and TestWise strategies, gated by `Critical Test Recall == 1.0`.
3. **Layer C — Live Execution & Seeded Defects:** Installing TestWise in Antigravity and running real tests against disposable multi-layer fixtures, including controlled defect injection.
4. **Layer D — Cold-Start & Independent Review:** Fresh-session evaluation with no prior conversation context plus external maintainer review.

## 3. Portability Model

- Vendor-neutral root-level `SKILL.md` frontmatter (`name: testwise`) compatible with `npx skills` (`vercel-labs/skills`) discovery as well as `.agents/skills/testwise/` and `.claude/skills/testwise/`.
- No required third-party Python packages, no OS-specific shell assumptions, and graceful degradation when an agent has no shell access.
