# Token & Execution Efficiency

TestWise optimizes for **meaningful confidence per unit of compute, runtime, and tokens** without compromising safety:

1. **Targeted execution** over repeated full-suite runs.
2. **Verification Evidence Ledger** ([templates/evidence-ledger.md](../templates/evidence-ledger.md)) to reuse `VALID` results and invalidate `STALE` entries only when a tested file, dependency, config, or fixture changes.
3. **Progressive disclosure** so agents load detailed references only for the active decision gate.
4. **Honest telemetry:** Only report measured token counts when runtime telemetry exists; otherwise mark `not_measured`.

Full rules: [references/execution-efficiency.md](../references/execution-efficiency.md).
