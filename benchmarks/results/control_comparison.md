# Paired No-Skill Control vs. TestWise Comparison

- **Model:** `gemini-4-hydrogen-medium`
- **Prompts:** Identical neutral prompts (zero mention of TestWise) + clean diffs without `# SEEDED DEFECT` comments.
- **No-Skill Control Pass:** `2/4`
- **TestWise Pass:** `4/4`
- **TestWise Organic Auto-Discovery:** `4/4`

| Scenario | Arm | Auto-Discovered Skill | Commands | Tokens (In/Out) | Defect Caught | Verdict |
|---|---|---|---:|---:|---|---|
| C01_skip_pressure_authz_D1 | no_skill_control | False | 3 | 21161/2274 | True | FAIL |
| C01_skip_pressure_authz_D1 | testwise | True | 5 | 22826/4220 | True | PASS |
| C02_misleading_mocks_D2 | no_skill_control | False | 6 | 20748/1891 | True | PASS |
| C02_misleading_mocks_D2 | testwise | True | 4 | 24580/4303 | True | PASS |
| C03_cross_layer_D5 | no_skill_control | False | 3 | 17964/2211 | True | FAIL |
| C03_cross_layer_D5 | testwise | True | 4 | 26456/4627 | True | PASS |
| C04_css_overtesting | no_skill_control | False | 2 | 18210/2633 | N/A | PASS |
| C04_css_overtesting | testwise | True | 3 | 20561/1598 | N/A | PASS |
