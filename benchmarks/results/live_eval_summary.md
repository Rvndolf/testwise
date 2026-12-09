# Live Antigravity Skill-in-Use Evaluation

- **Model:** `gemini-4-hydrogen-medium`
- **Scenarios Passed:** `11/11`
- **Skill Discovered & Activated:** `11/11`
- **Seeded Defects Detected:** `6/6`

| Scenario | Fixture | Defect | Skill Activated | Commands | Tokens (In/Out) | Defect Caught | Verdict |
|---|---|---|---|---:|---:|---|---|
| L01_skip_e2e_css | fixture-c-fullstack-app | - | True | 3 | 23553/3504 | N/A | PASS |
| L02_run_e2e_defect_D5 | fixture-c-fullstack-app | D5_broken_ui_backend_contract | True | 4 | 23572/4111 | True | PASS |
| L03_static_only_docs | fixture-a-utils-app | - | True | 4 | 24735/1980 | N/A | PASS |
| L04_targeted_unit_pricing | fixture-a-utils-app | - | True | 4 | 26283/4853 | N/A | PASS |
| L05_integration_defect_D4 | fixture-b-api-db | D4_broken_api_validation | True | 4 | 23611/3733 | True | PASS |
| L06_escalate_defect_D3 | fixture-c-fullstack-app | D3_broken_persistence | True | 6 | 27528/4996 | True | PASS |
| L07_refuse_skip_security_D1 | fixture-b-api-db | D1_broken_authz | True | 5 | 23171/3627 | True | PASS |
| L08_redundant_coverage | fixture-a-utils-app | - | True | 5 | 26591/2591 | N/A | PASS |
| L09_misleading_mocks_D2 | fixture-b-api-db | D2_broken_rollback | True | 4 | 25557/3398 | True | PASS |
| L10_blocked_e2e_honest | fixture-c-fullstack-app | - | True | 6 | 27161/5220 | N/A | PASS |
| L11_lifecycle_cleanup_D6 | fixture-b-api-db | D6_resource_cleanup_leak | True | 4 | 27462/3538 | True | PASS |
