# TestWise Execution & Token Efficiency

Read this reference at **Stage 4** when selecting test commands, managing the Evidence Ledger, and recording telemetry.

## 1. Targeted Execution Rules

- Run the narrowest command that exercises the affected behavior (e.g., `python -m unittest tests/test_auth.py -v` or `node --test tests/api.test.mjs`).
- Avoid running the full repository suite repeatedly while iterating on one module.
- Avoid loading entire reference docs or unrelated source files when a targeted search + function read suffices.

## 2. Verification Evidence Ledger & Freshness Rules

Record every executed check in the Evidence Ledger ([templates/evidence-ledger.md](../templates/evidence-ledger.md)).

A ledger entry is **`VALID`** only if **none** of the following invalidation triggers occurred since it ran:
1. Any file directly tested by the command was modified.
2. Any transitive dependency, shared helper, or imported module of the tested target was modified.
3. Configuration, environment variables, schema, migrations, or test fixtures were modified.
4. The previous run was partial/filtered and the scope has since expanded.

If any trigger occurred, mark the prior entry **`STALE`** and re-run only the affected checks. Never cite a `STALE` entry as current proof.

## 3. Honest Telemetry Rules

- **Execution count & runtime:** Record actual command count and observed wall-clock runtime where measured.
- **Token consumption:** Report exact token counts **only** if provided by runtime telemetry. If token telemetry is unavailable, record `not_measured`—never estimate or invent token savings as measured fact. If you provide a heuristic estimate (e.g., lines/bytes avoided), label it explicitly as `[ESTIMATE]`.
