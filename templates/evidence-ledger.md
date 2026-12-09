# Verification Evidence Ledger

| Entry ID | Target / Command | Failure Hypothesis / Behavior | Level | Result | Observable Evidence (Exit Code, Output, Runtime) | Freshness | Invalidation Trigger / Reason Repeated |
|---|---|---|---|---|---|---|---|
| E1 | `<exact command>` | `<behavior verified>` | `L1/L2/L3/L4` | `PASS/FAIL/BLOCKED` | `exit 0; <summary>; <ms>` | `VALID/STALE` | `<none / file changed>` |

## Telemetry Notes

- **Executed Commands:** `<count>`
- **Measured Runtime:** `<total ms or s>`
- **Token Telemetry:** `<measured count or not_measured>`
