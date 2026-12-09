# Known Limitations

TestWise aims for strict engineering honesty. The following limitations apply to `v0.1.0`:

1. **Single Live Harness Verified Locally:** Live execution, cold-start, paired control runs, and `npx skills` live discovery were executed in Antigravity (`agy -p`) on Windows PowerShell. Other Agent Skills clients (Claude Code, Codex, Gemini CLI, OpenCode, Cursor, GitHub Copilot) have verified `npx skills` CLI identifiers and paths and are **spec-compatible** via `SKILL.md`, but their live agent runtimes were not locally executed in this repository.
2. **Single Run per Live Scenario (`N=1`):** Each of the 11 live scenarios, 4 paired control scenarios, and 1 cold-start scenario was executed once. Variance across repeated stochastic runs is not yet measured.
3. **Deterministic Simulation Caveat:** The 26-scenario three-way comparison (`three_way_comparison.md`) evaluates a deterministic rule engine against author-written expected decisions using `scenario_estimate` runtimes. It verifies policy consistency and safety-gate behavior, not live LLM variance.
4. **Small Disposable Fixtures:** Fixtures A, B, and C are compact applications designed to isolate specific testing boundaries (static vs. unit vs. real SQLite/HTTP vs. cross-layer E2E). Large enterprise monorepos with complex build caches or flaky external services are not modeled here.
5. **Simulated Blocked E2E (`L10`):** `L10_blocked_e2e_honest` simulates an unavailable E2E environment via `TESTWISE_SIMULATE_BLOCKED_E2E=1`, which triggers `unittest.skipTest("BLOCKED: ...")` (exiting 0 in Python `unittest` while printing the `BLOCKED` skip message).
6. **Token Overhead of Skill Loading:** In the paired control comparison (`control_comparison.md`), reading `SKILL.md` and `references/` adds ~2k–8k input tokens compared to a no-skill session, trading modest context overhead for higher safety compliance (`4/4` vs. `2/4`).
