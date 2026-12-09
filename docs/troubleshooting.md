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

## 5. Agent Skills CLI (`npx skills`) Installation Issues
For full installation and verification commands, see [README.md](../README.md). Common CLI issues:
- **Node.js version:** `skills` requires Node.js 22.20 or later (`node -v`).
- **Windows PowerShell `npx.ps1` policy error:** If `npx` fails with `PSSecurityException` / `UnauthorizedAccess`, invoke `npx.cmd` instead (for example, `npx.cmd skills add Rvndolf/testwise --global --agent antigravity`).
- **Symlink permission errors:** Pass `--copy` to `npx skills add` to copy files instead of creating symlinks or junctions.
- **Unsupported `--agent` identifier:** An unknown ID fails with `[SKILLS_INVALID_AGENTS]` and prints the valid list. Use verified IDs such as `antigravity`, `antigravity-cli`, `claude-code`, `codex`, `opencode`, `gemini-cli`, `cursor`, or `github-copilot`.
- **Skill not discovered or wrong directory:** Run `npx skills list --global` (or `npx skills list` for project-local) to confirm the target path and start a fresh agent session so the client reloads its skill index.
