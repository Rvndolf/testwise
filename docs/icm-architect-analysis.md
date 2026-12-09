# ICM Architect Primary-Source Research Analysis

**Target repository:** `https://github.com/RinDig/icm-architect`  
**Default branch / HEAD inspected:** `main` (`8bc2f56`, 2026-10-24)  
**License:** MIT (`Copyright (c) 2026 Jake Van Clief`)  
**Observed repository stats:** 10,380 stars, 13 commits on `main`, 30+ public issues/PRs inspected  

---

## 1. Inspection Scope & Methodology

This analysis is based on direct read-only inspection of the `RinDig/icm-architect` repository tree, `README.md`, `SKILL.md`, `LICENSE`, `references/*.md`, `assets/templates/*`, `scripts/*.py`, commit history, and public issues/pull requests.

To avoid conflating documented behavior with interpretation, every section below distinguishes between:
- **Publicly documented behavior** (explicitly stated in `README.md`, `SKILL.md`, `references/`, or script docstrings).
- **Direct engineering observations** (patterns, omissions, and edge cases observed in the file tree, commit history, scripts, and open issues/PRs).

---

## 2. Repository Architecture

The repository is compact and self-contained with zero external runtime dependencies:

```text
icm-architect/
├── LICENSE                         # MIT (1,071 bytes)
├── README.md                       # Overview, install table, structure (3,997 bytes)
├── SKILL.md                        # Core skill entry point (13,319 bytes)
├── assets/
│   └── templates/                  # 14 Markdown/text starters (508–2,089 bytes each)
│       ├── CONTEXT.md
│       ├── stage-CONTEXT.md
│       ├── entry.md
│       ├── questionnaire.md
│       ├── bundle-schema.md, claim.md, concept.md, keep-out.txt, plan.md, source.md
│       ├── context-map-node.md, context-map-schema.md
│       └── object.md, process.md
├── references/                     # 4 on-demand reference guides
│   ├── core.md                     # 5-layer hierarchy, contract format, naming, library rules
│   ├── forms.md                    # 5 forms: skeletons, moves, failure modes
│   ├── system-map.md               # Audit pipeline for System map
│   └── bundle-from-sources.md      # Source-backed knowledge bundle pipeline
└── scripts/                        # 4 stdlib Python 3 scripts
    ├── index.py                    # Generates _index.md from frontmatter (76 lines)
    ├── links.py                    # Checks relative links & Inputs paths (164 lines)
    ├── quotes.py                   # Verifies verbatim quotes & keep-out list (235 lines)
    └── viz.py                      # Renders workspace graph to viz.html (18,245 bytes)
```

**Observation:** There is no `.github/workflows/` directory merged on `main` (an open PR #39 proposes adding CI and end-to-end workspace smoke tests). All validation scripts are designed to be copied into a target workspace's `_tools/` folder rather than executed as a packaged CLI.

---

## 3. Documentation & Progressive Disclosure Structure

### Publicly documented behavior
- **L0–L4 Context Hierarchy** (`references/core.md`):
  - **L0 (`AGENTS.md`):** Root routing ("Where am I?"), target 300–800 tokens, under ~60 lines.
  - **L1 (`CONTEXT.md`):** Pipeline/schema routing ("Where do I go?"), 200–500 tokens.
  - **L2 (stage `CONTEXT.md`):** Control point ("What do I do?"), naming exact backticked `Inputs` (split into working vs. reference), `Process`, `Outputs`, and `Check`.
  - **L3 (`references/`, `_shared/`):** Stable factory rules/schemas (500–2,000 tokens).
  - **L4 (`output/`):** Per-run product artifacts.
- **Per-step budget:** `SKILL.md` Invariant #7 caps a contract plus its inputs at roughly **8,000 tokens** ("Prevent, don't compress").
- **Routing vs. Content:** Catalog files store pointers, never payload. On-demand links at the bottom of `SKILL.md` tell the agent *when* to read each file in `references/`.

### Direct observation
- `SKILL.md` itself is 13,319 bytes (~183 lines)—compact enough to fit comfortably in an initial skill load, while pushing form-specific details into `references/` (totaling ~33.5 KB across 4 files).

---

## 4. Skill Design Philosophy

### Publicly documented behavior
- **10 Invariants:** One folder/one job; small stable entry file; numbering encodes order (`01_`, `02_`); every working folder has a `CONTEXT.md` contract; factory vs. product separation; every step ends at a check; load only what the step needs; plain text/linkable/queryable; status lives on disk; instantiate by copying templates.
- **3 Primitives:** **Sequence** (numbered stages), **Shelf** (folder of same-shaped files), **Catalog** (small routing file).
- **5 Forms:** Pipeline, Record library, Knowledge bundle, Context map, System map.
- **2 Modes:** **Build** (extract structure from dialogue -> pick form -> scaffold -> write contracts -> walk test) and **Restructure** (inventory -> find hidden form -> classify into Catalog/Contract/Factory/Product/Dead -> find referrers -> propose migration map -> migrate safely -> walk test).
- **Explicit Guardrails:**
  - *Don't over-structure:* Only climb from chat -> saved prompt/skill -> folders when the lower rung is genuinely repeating.
  - *Let it harden:* Fold unused stages, script checks that never fail, split growing contracts.
  - *Know where ICM loses:* Real-time multi-agent collaboration, high-concurrency serving, and automated mid-pipeline branching require framework code.

---

## 5. Validation Approach

### Publicly documented behavior
1. **Explicit Stage Checks:** Every stage `CONTEXT.md` ends with a concrete `## Check` (person, script, or small model). Non-human checks write `check.md` beside the output whose first line is `pass` or `fail: <why>`. A failure stops the pipeline immediately.
2. **The Walk Test:** A cold-start validation where an agent with no prior memory must:
   - Answer *where am I* and *where do I go* within `AGENTS.md` + at most two reads.
   - Verify any working folder contract names exact inputs, job, output, and check.
   - Determine status purely from disk (`output/` and `check.md`).
   - Confirm no routing file carries content and no fact is duplicated.
   - Run `python -I _tools/links.py` (or manually verify links if no shell is available).
   - Confirm contract + inputs stay under ~8,000 tokens.
3. **Deterministic Tooling:** Standard-library Python 3 scripts (`links.py`, `index.py`, `quotes.py`, `viz.py`), explicitly marked optional for agents without shell access.

---

## 6. Distribution & Portability Approach

### Publicly documented behavior
- Follows the open **Agent Skills** format (`SKILL.md` with YAML `name`, `description`, `license`, and folder name matching `icm-architect`).
- Uses `AGENTS.md` as the vendor-neutral entry point, with one-line pointers (`CLAUDE.md` holding `@AGENTS.md`, `GEMINI.md` holding `@./AGENTS.md`) instead of duplicated instruction files.
- `README.md` documents exact install paths across Codex (`~/.agents/skills/` or `.agents/skills/`), Gemini CLI (`~/.gemini/skills/` or `~/.agents/skills/`), Hermes Agent (`~/.hermes/skills/`), Claude Code (`~/.claude/skills/` or `.claude/skills/`), Claude apps (zip upload), Cursor, GitHub Copilot, and shell-less/generic agents.

---

## 7. Observed Limitations & Community Issue Signals

Inspecting the scripts and public issues/PRs reveals concrete gaps we must avoid repeating in TestWise:

1. **Silent CLI / Flag Failures in `links.py`:** Issue #29 and PR #30 document that `links.py` silently exited `0` with `"0 files"` when given a nonexistent/non-directory `ROOT` or malformed flags.
2. **Scanning Ignored Files:** Issue #21, PR #22, and PR #41 show `links.py` scanning files covered by `.gitignore` or ignored directories, producing false positives.
3. **Markdown Fence Parsing Edge Cases:** PR #35 highlights that simple 3-backtick toggles fail when examples use longer fences (```` ```` ````) containing nested ``` ``` ``` blocks.
4. **No Merged CI or Automated Smoke Tests:** Despite 10k+ stars, `main` has no merged `.github/workflows/` test suite (PR #39 remains open).
5. **No Behavioral Benchmark Suite:** ICM Architect relies on manual/agent execution of the Walk Test; there is no automated benchmark measuring whether an agent using the skill actually makes better decisions than a baseline agent.
6. **No Risk/Safety-Gate Model:** ICM Architect is a workspace-organization skill, not a software-testing skill—it does not define risk tiers, test selection rules, E2E justification, or critical-test recall gates (TestWise must design these from first principles).

---

## 8. Design Patterns Adopted by TestWise

From ICM Architect, TestWise directly adopts:

1. **Concise `SKILL.md` + Progressive Disclosure:** Keep `SKILL.md` compact and route to `references/` only when a specific decision step requires it.
2. **Explicit Stage Completion Checks:** Every stage of the TestWise decision workflow ends with a concrete, observable check before advancing.
3. **Cold-Start Validation (Walk-Test Philosophy):** Verify that a fresh agent with zero prior conversation context can discover, understand, and apply TestWise from the installed skill alone.
4. **Zero-Dependency Standard-Library Python Tooling:** Keep all validation and evaluation scripts in Python 3.9+ stdlib so any environment with Python can run them without `pip install`.
5. **Vendor-Neutral Agent Skills Packaging:** Conform strictly to `agentskills.io` metadata (`name: testwise` matching the folder) and avoid vendor-locked tool assumptions.
6. **Explicit Guardrails ("Know where it loses"):** State clearly when TestWise should *not* override safety domains or when a task is too trivial to warrant heavy ceremony.

---

## 9. What TestWise Improves Upon

TestWise extends and hardens the ICM Architect pattern in five areas:

1. **Strict CLI & Parser Validation:** `scripts/validate_links.py` and `scripts/validate_skill.py` fail fast (exit 2) on invalid arguments or missing roots, respect `.gitignore` patterns, and track variable-length Markdown code fences (`>=` opening backtick/tilde count).
2. **Four-Layer Empirical Validation:** Instead of relying solely on structural checks and manual walk tests, TestWise is validated across:
   - Layer A: Automated structural & link checks (`unittest`)
   - Layer B: 24+ independent benchmark scenarios with a 3-way strategy comparison
   - Layer C: Live execution in Antigravity on 3 disposable multi-layer fixture apps + seeded defect experiments
   - Layer D: Cold-start fresh-session validation + independent review
3. **Mandatory Safety Gate (`Critical Test Recall == 1.0`):** TestWise separates safety-critical test retention from overall efficiency scores so a strategy can never "score well" by skipping auth, security, or data-integrity checks.
4. **Verification Evidence Ledger with Freshness Rules:** Explicit tracking of what was run, exact command/exit-code evidence, and concrete invalidation triggers so agents neither re-run still-valid tests nor trust stale results.
5. **Honest Telemetry & Blocked Reporting:** TestWise never invents token savings or hides missing test environments; unmeasured telemetry is explicitly labeled `not_measured`, and blocked checks are reported as `BLOCKED`.
