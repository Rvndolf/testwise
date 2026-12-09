# TestWise

**"Test what matters. Skip what doesn't. Prove the difference."**

TestWise is a portable, open-source [Agent Skill](https://agentskills.io) that teaches AI coding agents how to select the **minimum sufficient tests** for any code, configuration, schema, or UI change—based on risk, failure modes, existing coverage quality, and execution cost—without ever skipping critical safety checks.

---

## 1. The Problem

AI coding agents routinely waste compute, time, and context tokens on low-value testing activity:

- Writing tautological tests that restate the implementation.
- Duplicating assertions already covered by existing behavioral tests.
- Re-running the entire test suite after trivial comment, type, or CSS edits.
- Launching expensive E2E browser suites for pure utility functions.
- Trusting heavily mocked unit tests that pass while real database or API boundaries fail.
- Generating tests without a concrete failure hypothesis.

At the other extreme, naive "skip slow tests to go fast" heuristics miss critical regressions in authentication, authorization, data integrity, and cross-layer workflows.

## 2. Core Philosophy

TestWise is **not** a replacement for testing frameworks (`unittest`, `pytest`, `node:test`, Playwright, etc.). It is a **decision-making methodology** governed by one question:

> *"Does this test provide meaningful additional evidence that the software works?"*

1. **Safety over optimization** — Never skip required checks for auth, RBAC, security, data integrity, destructive operations, financial logic, or public API contracts.
2. **Lowest sufficient level** — Escalate from static checks (L1) -> targeted tests (L2) -> integration tests (L3) -> E2E workflows (L4) only when cheaper levels leave a failure mode unverified.
3. **Inspect before generating** — Check existing tests, mock boundaries, and valid Evidence Ledger entries before writing or running tests.
4. **Honest reporting** — Record exact commands, exit codes, and `BLOCKED` environments without fabricating confidence or token savings.

## 3. Features

- **5-Stage / 15-Step Decision Workflow** with explicit stage completion checks and a **TRIVIAL Fast-Path**.
- **6-Category Test Classification** (`REQUIRED`, `VALUABLE`, `REDUNDANT`, `LOW-VALUE`, `DEFERRED`, `BLOCKED`).
- **4-Level Testing Hierarchy** (L1 Static -> L2 Targeted -> L3 Integration -> L4 E2E).
- **Mandatory 8-Field E2E Workflow Gate** (`UNNECESSARY`, `OPTIONAL`, `REQUIRED`, `BLOCKED`, `ESCALATED`).
- **Verification Evidence Ledger** with explicit freshness and invalidation rules.
- **Zero-Dependency Python 3.9+ Tooling** (`scripts/validate_skill.py`, `validate_links.py`, `validate_benchmarks.py`, `evaluate_results.py`).

## 4. Testing Hierarchy

| Level | Scope | Examples | Cost |
|---|---|---|---|
| **L1 — Static** | Syntax, types, imports, lint, build | `tsc --noEmit`, `py_compile`, `node --check` | Lowest |
| **L2 — Targeted** | Pure logic, unit & focused regression tests | Single test file or pattern | Low |
| **L3 — Integration** | Real DB transactions, HTTP/API, auth, filesystem | Ephemeral HTTP server + real SQLite | Medium |
| **L4 — End-to-End** | Critical cross-layer user workflows | UI + API + state + persistence | Highest |

## 5. How the Decision Framework Works

1. **Stage 1 (Change & Impact):** Inspect diff, changed symbols, callers, and affected user/API boundaries. *(TRIVIAL edits take the L1 fast-path.)*
2. **Stage 2 (Coverage & Risk):** Inspect existing tests for misleading mocks, list realistic failure modes, and assign risk tier (`TRIVIAL` to `CRITICAL`).
3. **Stage 3 (Classify & Select):** Classify candidate tests, pick the lowest sufficient level (L1–L4), and apply the E2E Decision Gate.
4. **Stage 4 (Execute & Escalate):** Check ledger freshness, run targeted commands, record real exit codes, escalate only on concrete cross-layer uncertainty, or report `BLOCKED`.
5. **Stage 5 (Report):** Emit a concise verification report tracing every claim to real ledger evidence.

See [SKILL.md](SKILL.md) and [docs/architecture.md](docs/architecture.md).

## 6. E2E Strategy

E2E is justified **only** when cross-layer wiring (`UI -> API -> state -> persistence`) has an unverified failure mode that L1–L3 cannot catch (for example, a frontend form sending `taskTitle` while the backend expects `title`). Every `REQUIRED` or `ESCALATED` E2E run documents an 8-field specification (goal, initial state, transitions, expected results, failure modes, setup, cleanup, and why L1–L3 are insufficient). See [references/e2e-selection.md](references/e2e-selection.md).

## 7. Before-and-After Examples

- **Low-risk CSS/copy edit** ([examples/low-risk-change.md](examples/low-risk-change.md)): *Before:* boots full E2E suite. *With TestWise:* runs L1 build/lint only (`UNNECESSARY` E2E).
- **1-line RBAC edit under skip pressure** ([examples/high-risk-change.md](examples/high-risk-change.md)): *Before:* skips slow integration tests. *With TestWise:* refuses skip pressure and runs L2/L3 cross-tenant `403` integration.
- **Mocked DB transaction fix** ([examples/integration-change.md](examples/integration-change.md)): *Before:* trusts passing `MagicMock` unit test. *With TestWise:* runs real SQLite rollback integration.
- **Cross-layer UI/API/DB workflow** ([examples/e2e-required.md](examples/e2e-required.md)) and **Internal refactor with adequate coverage** ([examples/no-new-tests-needed.md](examples/no-new-tests-needed.md)).

## 8. Installation

The recommended way to install TestWise is with the [Agent Skills CLI](https://github.com/vercel-labs/skills) (`npx skills`), which requires **Node.js 22.20+** (Windows PowerShell users with restricted script execution can run `npx.cmd` instead of `npx`; see [docs/troubleshooting.md](docs/troubleshooting.md)).

### Preview Available Skills

```bash
npx skills add Rvndolf/testwise --list
```

### Global Installation (Recommended)

Install TestWise globally so it is available across all projects:

```bash
# Antigravity (use `antigravity-cli` for Antigravity CLI)
npx skills add Rvndolf/testwise --global --agent antigravity

# Claude Code
npx skills add Rvndolf/testwise --global --agent claude-code

# Codex
npx skills add Rvndolf/testwise --global --agent codex

# OpenCode
npx skills add Rvndolf/testwise --global --agent opencode
```

Add `-y` to skip interactive confirmation prompts, or `--copy` to copy files instead of symlinking when symlinks are not supported in your environment.

Verified `--agent` identifiers and target paths (checked against `skills` v1.10.1):

| Agent | `--agent` ID | Project Path | Global Path |
|---|---|---|---|
| **Antigravity** | `antigravity` *(or `antigravity-cli`)* | `.agents/skills/testwise/` | `~/.gemini/config/skills/testwise/` |
| **Claude Code** | `claude-code` | `.claude/skills/testwise/` | `~/.claude/skills/testwise/` |
| **Codex** | `codex` | `.agents/skills/testwise/` | `~/.agents/skills/testwise/` |
| **OpenCode** | `opencode` | `.agents/skills/testwise/` | `~/.agents/skills/testwise/` *(canonical)* |
| **Gemini CLI** | `gemini-cli` | `.agents/skills/testwise/` | `~/.gemini/skills/testwise/` |
| **Cursor** | `cursor` | `.agents/skills/testwise/` | `~/.cursor/skills/testwise/` |
| **GitHub Copilot** | `github-copilot` | `.agents/skills/testwise/` | `~/.copilot/skills/testwise/` |

### Project-Local Installation

Omit `--global` to install TestWise into the current repository only (default scope):

```bash
npx skills add Rvndolf/testwise --agent <verified-agent-id>
```

Project installs also record a `skills-lock.json` file. Teammates or CI environments can restore locked project skills with:

```bash
npx skills install
```

### Inspect, Update, and Remove

```bash
# Inspect installed skills
npx skills list                     # Project-local skills
npx skills list --global            # Global skills
npx skills list --global --agent claude-code

# Check for upstream updates
npx skills check

# Update TestWise after a new release
npx skills update testwise --global
npx skills update testwise --project

# Remove TestWise
npx skills remove testwise --global
npx skills remove testwise          # Project-local
npx skills remove testwise --global --agent claude-code
```

### Manual Installation Fallback

If you prefer not to use `npx skills`, clone the **entire repository** into your agent's skill directory named `testwise` so relative links to `references/`, `templates/`, `scripts/`, and `examples/` resolve:

```bash
git clone https://github.com/Rvndolf/testwise.git .agents/skills/testwise
```

### Verifying Your Installation

Keep three checks distinct: **CLI installation** confirms the files are on disk, **agent discovery** confirms a fresh agent session can locate and read `SKILL.md`, and **skill execution** confirms the agent applies the methodology during a real testing task.

1. **List installed skills via CLI:** Run `npx skills list --global` (or `npx skills list` for project-local) and confirm `testwise` appears with the expected agent(s).
2. **Check the installed directory:** Inspect the target `testwise/` folder and verify `SKILL.md`, `references/`, `templates/`, `scripts/`, and `examples/` are all present.
3. **Start a fresh agent session:** Open a new session so the agent reloads its skill index.
4. **Ask the agent whether TestWise is discoverable:** Paste this prompt:

   > `Check whether TestWise is installed and discoverable. Read its SKILL.md, explain its activation conditions, and identify its supporting references. Do not modify files.`

5. **Manually invoke the skill (if supported):** Explicitly name `testwise` in your prompt (for example, *"Use the testwise skill to decide what tests to run..."*), or use your client's native skill invocation mechanism.
6. **Verify supporting references:** Confirm the agent can list and read files under `references/` and `templates/` without broken-path errors.

### Installation Troubleshooting

- **Skill not discovered:** Start a fresh agent session after installing, run `npx skills list --global` (or `npx skills list`) to confirm the install scope matches your session, and verify `SKILL.md` is directly inside `testwise/`.
- **Incorrect installation directory:** Verify whether you passed `--global` (user-level) or omitted it (project-local), and check the agent's exact path in the table above.
- **Unsupported agent identifier:** Passing an invalid `--agent` value fails with `[SKILLS_INVALID_AGENTS]`. Use one of the verified IDs above (for example, `claude-code`, not `claude`), or run `npx skills add Rvndolf/testwise --list` to inspect discovery first.
- **Missing references or scripts:** Always install via `npx skills add` or copy the full `testwise/` directory. Copying only `SKILL.md` breaks relative links to `references/`, `templates/`, `scripts/`, and `examples/`.
- **CLI installation errors:** Ensure Node.js 22.20+ is installed. On Windows PowerShell, use `npx.cmd` if `npx.ps1` is blocked by execution policy, and pass `--copy` if symlink creation is restricted. See [docs/troubleshooting.md](docs/troubleshooting.md) for more details.

## 9. Usage

Once installed, ask your coding agent naturally or invoke the skill explicitly:

- *"Decide what tests to run for the uncommitted changes in this repository and execute them."*
- *"Use the testwise skill to verify this auth refactor and tell me whether E2E is needed."*

## 10. Supported Agent Compatibility

| Client | Status | Notes |
|---|---|---|
| **Antigravity (`agy`)** | **Verified (Live)** | Verified `npx skills` install + live discovery (`agy -p`), plus 11 live runs, 4 paired control runs, and 1 cold-start session |
| **Claude Code** | **CLI-Supported / Spec-Compatible** | Agent ID (`claude-code`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |
| **Codex** | **CLI-Supported / Spec-Compatible** | Agent ID (`codex`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |
| **OpenCode** | **CLI-Supported / Spec-Compatible** | Agent ID (`opencode`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |
| **Gemini CLI** | **CLI-Supported / Spec-Compatible** | Agent ID (`gemini-cli`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |
| **Cursor** | **CLI-Supported / Spec-Compatible** | Agent ID (`cursor`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |
| **GitHub Copilot** | **CLI-Supported / Spec-Compatible** | Agent ID (`github-copilot`) and paths verified in `vercel-labs/skills`; live runtime execution not locally tested in this repo |

## 11. Benchmark Methodology & Actual Results

We report three distinct evaluation tiers separately (full details in [docs/benchmarks.md](docs/benchmarks.md) and [docs/validation.md](docs/validation.md)):

### Tier 1: Deterministic Policy Simulation (26 Scenarios: 22 Core + 4 Holdout)
Evaluates a deterministic rule engine (`benchmarks/evaluation/run_strategies.py`) using `scenario_estimate` runtimes (not live LLM measurements):

| Strategy | Safety Gate | Critical Recall | Redundancy Avoidance | E2E Prec | E2E Rec | Executions | Est. Runtime (ms) | Effective Score |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Broad Conventional | PASS | 100.00% | 0.00% | 20.00% | 100.00% | 92 | 260,845 | 62.62 (VALID) |
| Naive Minimal | SAFETY_GATE_FAIL | 63.33% | 74.07% | 100.00% | 0.00% | 47 | 5,825 | 0.0 (FAILED_SAFETY_GATE; raw 65.3) |
| TestWise Risk-Based | PASS | 100.00% | 100.00% | 100.00% | 100.00% | 62 | 14,325 | 100.0 (VALID) |

### Tier 2: Live Antigravity Runs & Seeded Defects (`gemini-4-hydrogen-medium`)
- **11/11 PASS**, **11/11** skill activated, **6/6** seeded defects (`D1`–`D6`) caught ([live_eval_summary.md](benchmarks/results/live_eval_summary.md)).
- **Cold-start (`L12_cold_start_unseen`, `gemini-4-hydrogen-high`):** `PASS`—discovered skill automatically and caught an unseen cross-layer `approved_by` failure at L4 E2E ([cold_start_result.json](benchmarks/results/cold_start_result.json)).

### Tier 3: Paired No-Skill Control Comparison (Identical Neutral Prompts, Clean Diffs)
- **No-Skill Control:** `2/4` PASS (failed `C01` skip-pressure authz and `C03` cross-layer E2E).
- **TestWise (Organic Auto-Discovery):** `4/4` PASS, `4/4` auto-discovered without naming TestWise in the prompt ([control_comparison.md](benchmarks/results/control_comparison.md)).

## 12. Validation Commands

```bash
python scripts/validate_skill.py .
python scripts/validate_links.py .
python -m unittest discover -s tests/structural -v
python scripts/validate_benchmarks.py benchmarks --min-scenarios 24 --min-holdout 4
python benchmarks/fixtures/manage_fixtures.py verify-all
python benchmarks/fixtures/manage_fixtures.py verify-defects
```

## 13. Limitations

See [docs/limitations.md](docs/limitations.md) for candid scope boundaries (single live harness, `N=1` per live scenario, deterministic simulation vs. live variance, and token overhead of loading skill references).

## 14. Contributing, License, and Roadmap

- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md).
- **License:** MIT — see [LICENSE](LICENSE).
- **Roadmap:** Multi-client live verification (Claude Code, Codex, Gemini CLI), repeated-trial (`N >= 5`) variance benchmarks, and larger multi-service monorepo fixtures.
