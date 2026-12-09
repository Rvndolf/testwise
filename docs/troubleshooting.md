# Troubleshooting

## 1. Windows PowerShell Command Chaining
Windows PowerShell 5.1 does not support `&&` or `||`. Use `;` and check `$LASTEXITCODE` when chaining commands.

## 2. Missing `pytest` or `PyYAML`
TestWise scripts use **Python 3.9+ standard library only** (`unittest`, `json`, `re`, `pathlib`, `urllib`). If `pytest` is absent in a target environment, use `python -m unittest`.

## 3. Blocked E2E or External Service Environments
If a `REQUIRED` L3 or L4 check cannot run (e.g., no headless browser, missing database service, or sandbox network restriction):
- Do **not** replace it with a passing mock and report `HIGH` confidence.
- Classify the check as `BLOCKED`, execute all lower-level checks (`L1`–`L3`) that can run, and cap the report's Confidence Verdict at `PARTIAL`.

## 4. Shell-Less Agent Environments
If an agent cannot execute terminal commands, it can still apply Stages 1–3 of `SKILL.md` to produce a `test-plan.md`, classify candidate tests, and mark execution as `BLOCKED` (awaiting runner).
