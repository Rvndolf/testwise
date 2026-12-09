# TestWise Reporting & Honesty Standard

Read this reference at **Stage 5** when producing the final verification report.

## 1. Required Report Sections

Use [templates/validation-report.md](../templates/validation-report.md). Every report must state:
1. **Change & Risk Summary:** Affected files, realistic failure modes, assigned risk tier.
2. **Executed Checks & Real Evidence:** Exact commands run, exit codes, pass/fail counts, and observed output snippets.
3. **Skipped / Deferred Tests & Rationale:** Why each skipped check was `REDUNDANT`, `LOW-VALUE`, or `DEFERRED`.
4. **E2E Decision:** Verdict (`UNNECESSARY`, `OPTIONAL`, `REQUIRED`, `BLOCKED`, `ESCALATED`) and 8-field spec if run.
5. **Escalations & Blockers:** Any failures that triggered escalation, or any `BLOCKED` checks with exact cause.
6. **Confidence Verdict:** `HIGH` (all required checks passed), `PARTIAL` (some checks `BLOCKED` or `DEFERRED`), or `FAILED` (unresolved failure).

## 2. Anti-False-Confidence Checklist

- Did every check reported as `PASS` actually run **after** the final code edit?
- Are skipped tests genuinely covered or low-risk, rather than skipped due to convenience?
- If any `REQUIRED` test or E2E workflow could not run, is it explicitly marked `BLOCKED` and the verdict capped at `PARTIAL`?
- Are unmeasured metrics (such as token counts) marked `not_measured` rather than guessed?
