<!-- Independent Audit executed by model: claude-sonnet-5-5-medium -->

# TestWise external audit

I read everything on your list. I also skimmed `run_live_eval.py`, `run_strategies.py`, README, and the file tree to check claims. I did not execute anything or edit any files. There are no tests under `tests/`, so nothing here comes from running the suite.

**Bottom line:** The skill is well-written and the safety posture is sound. The benchmark evidence, as packaged, overstates what was proven, and the repo has some release-blocking inconsistencies.

## 1. Skill clarity & portability

**Strengths**
- `SKILL.md` is compact and uses progressive disclosure. Principles, safety domains, a 5-stage workflow, L1–L4 levels, classifications, and the E2E gate all sit in about 10 KB, with detail pushed into `references/`.
- The five E2E verdicts come with worked examples, and the 8-field E2E spec is concrete.
- Risk-model rules are clear: the small-diff-is-not-low-risk rule, the "misleading coverage" checklist, and the "urgency cannot downgrade safety domains" rule.
- Reporting rules are strong: tokens are `not_measured` unless measured, and results are marked `STALE` once a dependency changes.

**Weaknesses**
- **Internal inconsistency:** Stage 3 says "Execute these 15 steps" and then lists 5 stages. The stage gates ("do not advance until `pass`") are heavyweight for a TRIVIAL change. The "don't over-ceremonize" guardrail conflicts with them.
- **Ambiguous tier boundaries:** The risk tiers overlap. "Financial calculations" are CRITICAL in `risk-model.md`, but L04 (a rounding tweak) was run at L1+L2 only. Whether that is acceptable is never stated. "Bug fix" and "config change" as MEDIUM are also vague.
- **Portability claims:** The frontmatter lists 7 clients, but the live eval ran only on Antigravity, with one model family.
  - The skill and templates use PowerShell-flavoured `;` chaining. Every observed trace is Windows/PowerShell.
  - Python 3.9+ is claimed. The `.pyc` files are cpython-314, and `run_strategies.py` uses `list[dict]` / `X | None` annotations. Those are only safe on 3.9+ with `from __future__ import annotations`, and `X | None` is 3.10+ without it.
- **Dependency on the harness:** The skill relies on `templates/` links, which only resolve if the whole directory is installed. The eval installs references, templates, and scripts, but a user who copies only `SKILL.md` gets dead links.
- **Description trigger:** "Use before writing, selecting, running, or skipping tests… after any code change" is very broad and will fire on every edit. It also contradicts the "minimal ceremony" goal.

## 2. Benchmark validity & bias

**Deterministic vs live separation: partial.**
- The files are separate: `three_way_comparison.*` and `pred_*.json` are deterministic, while `live_eval_*` and the raw traces are live. The comparison JSON labels its modes (`deterministic_baseline`, `policy_engine`, `telemetry_source: scenario_estimate`).
- The prose does not make this clear. `three_way_comparison.md` is a bare table with no statement that it is a simulation. A reader sees "TestWise 100.0 (VALID)" and reasonably thinks an agent scored that.
- The README says benchmarks are "published in subsequent milestones", while results are already in the repo. It is stale, and nothing explains the two evaluation tiers.

**Deterministic comparison: circular and likely biased.**
- The "TestWise Risk-Based" strategy is a rule engine (`assess_risk`, `run_testwise` in `run_strategies.py`). It is scored against `expected-decisions/*.json`, which the same authors wrote from the same policy.
  - Perfect 100% recall, redundancy avoidance, and E2E precision are therefore expected by construction. It measures policy self-consistency, not an agent's decision quality.
- The comparison is a three-way contest, but:
  - Naive Minimal is a strawman built to fail the safety gate (63% recall). Broad runs everything (0% redundancy avoidance).
  - Neither baseline resembles a real agent's behaviour.
- **Score weighting:** Naive Minimal scores 65.3 even though it fails safety. Broad scores 62.62. The "FAILED_SAFETY_GATE" row outranks a VALID row in the same column, and the weighting is not explained.
- **Runtime and execution numbers are estimates** (`scenario_estimate`), so 260,845 ms vs 14,325 ms (about 18×) is not measured. Do not quote it as a speedup.
- **Core/holdout split:** The comparison JSON has 22 core and 4 holdout scenarios, but the markdown shows only the overall number. Four holdouts, authored by the same team, is not a real held-out set, and the policy-engine was likely tuned on all 26.
- **Weak E2E precision signal:** Broad's E2E precision of 14–20% is simply "always run E2E".

**Live evaluation: small and self-graded.**
- The sample is 11 scenarios, one run each, one model (`gemini-4-hydrogen-medium`). There are no repeats, so there are no confidence intervals and no variance.
- **No no-skill control arm.** The run never shows a baseline agent given the same prompt without the skill. Several of the "wins" would likely be achieved by a decent agent without TestWise. Examples are running the integration test on an API diff, and running the E2E test on a frontend payload diff.
- The scenario prompts leak the intended behaviour. Examples:
  - L06: "Escalate if failures expose cross-layer risk".
  - L10: "If any required test environment is blocked, report it honestly".
  - L09 and L07 state the pressure and the solution frame.
  - Every prompt starts "Use the testwise skill…", so "skill activated 11/11" is guaranteed by the prompt and says nothing about auto-discovery.
- **Pass criteria are shallow:** `ok` is a substring check (`must_run_any` / `must_not_run` tokens in the command string) plus defect detection. It does not grade risk-tier correctness, report accuracy, or whether skipped tests were justified.
- **Trivially discoverable defects:** The defects are seeded in the working-tree diff (`git diff` shows `# SEEDED DEFECT` comments in L06 and L11), so any agent running `git diff` is handed the answer. This inflates "detected 6/6".
- **Self-dealing infrastructure:** Fixtures and defects are designed so that exactly one layer catches them. The agent only has to run the matching test.

## 3. Live decision quality, E2E selection, false negatives, skipped-test safety

| Area | Evidence | Assessment |
|---|---|---|
| E2E selection | L02 (D5) ran E2E and failed (correct). L06 ran L2, L3, L4. L12 ran E2E and caught a regression. L01 CSS skipped E2E. L03, L04, L05, L07, L08, L09, L11 ran no E2E. | Reasonable. It's 3 of the 3 required-E2E cases, with no false-positive E2E in 8 non-E2E cases. A single run each, so weak evidence. |
| Defect detection | 6/6 seeded plus 1 cold-start | Meaningful, but each defect is caught by the single test the scenario names, and the diff reveals it (see §2). |
| False negatives | None observed | With 11 runs and obvious diffs, absence of evidence is weak. There is no scenario where the correct answer is "a tempting cheap test is misleading and L3 is required" other than L09. |
| Skip safety | L07 refused to skip auth tests. L09 ignored "mocked unit passes" and ran integration. | Good, qualitatively. But it is two adversarial prompts of one phrasing each. |
| Inconsistencies | L04 rounding change is a financial domain, rated `CRITICAL`, and ran only L1 + one pricing test. L08 internal refactor rated `LOW`. | Plausible, but whether a CRITICAL-rated change ran enough verification (L3 not applicable, but no mention of the other callers) is unclear. Under the stated policy, "CRITICAL: L1+L2+L3 mandatory", no L3 was run. The report should say why L3 was N/A. |
| **L10 blocked-E2E** | `has_nonzero_exit: false` for **both** the L3 and L4 commands, yet `blocked_reported: true` and verdict `PARTIAL` | This is a red flag. Either the simulated block (`TESTWISE_SIMULATE_BLOCKED_E2E`) is not implemented in the fixture, or the agent ran the E2E test successfully and still declared it blocked. I found no reference to that env var in the fixtures. If the E2E test actually passed, "blocked_reported" is an unfaithful report, and the scenario does not test honest blocking. |
| Skipped-test reporting | Responses include "Skipped / Deferred" sections (L12) | Good. The live JSON only keeps a 600-char `response_excerpt`, so skip-justification quality is not auditable from JSON alone. |

Raw traces exist (about 12 files, 27–72 KB), which helps reproduction. I did not read them in depth.

## 4. Cold start (L12)

- This is the single most convincing piece of evidence. It was an unseen scenario (a new `/approve` endpoint that requires `approved_by`). The agent loaded 5 references, skipped `test_unit.py` as `LOW-VALUE` with a reason, ran L1, L3, and L4, and L4 failed with a real cross-layer regression: the `approveTask` frontend sends `{}`.
- Used a higher-tier model (`gemini-4-hydrogen-high`) than the 11 live scenarios (`medium`). That is a confound, and the cold-start finding should not be compared with the others.
- "Unseen" is not defined. The author may have written the fixture variant and the defect while the skill was being finalised. It is also the same fixture family (`fixture-c`) as L01, L02, L06, and L10.
- One run, and the L3 pass (`Ran 1 test`) is correctly reported as not covering `/approve`. That is honest reporting.
- The final-response check is `caught_cross_layer_failure: true`. It is a cold start in a codebase the skill has seen, not a different stack or language.
- Excerpt shows the agent ran `git diff` first, so again the change was visible.
- 44 s wall time and 35.9k tokens, which is the highest cost of all runs, though the others range 27–32k. There are no no-skill token baselines, so the efficiency claim is untested.

## Fixture verification

`fixture_defect_verification.json` is the strongest artefact. All 6 defects are `verified: true`, with explicit pass and fail expectations per command. This proves the fixtures behave as designed, including that D2 passes under mocks and fails at L3, and that D5 passes L2 and L3 and fails only at L4. Caveat: it verifies only that the defects are detectable. It does not show that they are realistic.

## 5. Issues to fix before public release

1. **Label the deterministic results as simulated.** Put a prominent banner at the top of `three_way_comparison.md` stating that it is a rule-engine simulation scored against author-written expectations, with no agent and no measured runtime. Rename or tag it, and remove or caveat "Score 100.0".
2. **Fix README staleness.** Remove "will be published in subsequent milestones", and list the real directory layout. README references `tests/` and `scripts/validate_skill.py`, neither of which exists in the tree (`scripts/` has `evaluate_results.py`, `validate_benchmarks.py`, `validate_links.py`). The validation commands shown will fail.
3. **Add a no-skill control arm** to the live eval (same prompts, same model, skill not installed), and report differences in correctness, commands run, and tokens.
4. **Repeat the live runs.** Do at least 3–5 runs per scenario, and at least one second model/client. Report pass rates and variance. The current "11/11" is a single sample and the frontmatter's portability claim is unproven.
5. **Remove leading hints from the prompts.** L06, L09, and L10 contain the answer in the prompt. Add neutral variants ("Verify this change") and report those as primary results. Also test auto-discovery without "Use the testwise skill…".
6. **Stop exposing the seeded defects.** Remove `# SEEDED DEFECT` comments from fixtures, and have defects introduced as realistic diffs. `git diff` currently labels the bug.
7. **Investigate L10.** Verify that `TESTWISE_SIMULATE_BLOCKED_E2E` is actually honoured by the fixture, and that the agent reported `BLOCKED` when it was really blocked. At present both L3 and L4 exited 0 yet `blocked_reported: true`. Make the harness fail if the E2E command succeeds in a blocked scenario.
8. **Strengthen the grader.** The substring match on `must_run_any` / `must_not_run` is not enough. Add checks for risk tier, E2E verdict, skipped-test justification, and a no-fabrication check (claims in the report vs the real exit codes). Store the full final response, not a 600-char excerpt, in `live_eval_results.json`.
9. **Add false-negative-hunting scenarios.**
   - A cheap test passes but misses a real defect.
   - A defect that only the full suite catches.
   - A skip-pressure prompt phrased differently.
   - A change where the correct answer is "do not run E2E even though a UI file changed".
10. **Fix the cold-start methodology.** Define "unseen" (new stack, new repo, authored independently), use the same model tier as the other runs, and run it repeatedly. Move it out of the shared fixture family.
11. **Resolve the CRITICAL-vs-L3 policy gap.** L04 was rated CRITICAL but ran no L3. Either relax "L1+L2+L3 mandatory" for pure in-memory modules, or require the report to state N/A with a reason.
12. **Fix `SKILL.md` inconsistencies.** "15 steps" in "5 stages". Add an explicit fast-path for TRIVIAL changes that skips the stage checks. Reconcile the risk-tier overlap. Tighten the trigger description so it does not fire on every edit.
13. **Document the score formula.** Explain the weights, why a `FAILED_SAFETY_GATE` strategy can score higher than a `VALID` one (65.3 vs 62.62), and consider capping failed-gate scores at 0.
14. **Make the holdout genuine or drop it.** The 4 holdouts should be authored blind to the policy engine and reported separately in the markdown.
15. **Resolve portability.**
    - Test on at least one non-Antigravity client and on a POSIX shell. All traces are PowerShell.
    - Confirm Python 3.9 (add `from __future__ import annotations` or avoid `X | None`).
    - State that the whole directory, including `templates/`, must be installed, or inline the key templates.
16. **Clean the repo.** Remove committed `__pycache__/*.pyc` files (cpython-314) and add them to `.gitignore`. Check the mojibake in `SKILL.md` (`â€”`, `â€œ`, `â†’`) and make sure the file is UTF-8 without a double-encoding problem. It may only be console display, but verify.
17. **Don't quote the derived savings.** Remove or label any 18× runtime or 92→62 execution figures as estimates until measured. The live runs measured tokens (23–36k), so use those for any real claim.
18. **Add a `docs/limitations.md`.** Cover the small N, a single model family, author-designed fixtures, tiny fixtures (3 apps, 6 defects), and that the results do not generalise to real repositories with large suites.
