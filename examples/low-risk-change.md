# Example: Low-Risk Change (Static Verification Only)

## Context
A web application's marketing footer has a spacing and copy adjustment in `src/styles/footer.css` and `src/components/FooterCopy.ts` (static string constant). No logic, API calls, or state transitions are touched.

## TestWise Decision

- **Risk Tier:** `TRIVIAL`
- **Failure Modes:** CSS syntax error, broken TypeScript import/syntax, broken production bundle.
- **Selected Checks:**
  - `L1` (`REQUIRED`): Run linter and `npm run build` / `tsc --noEmit`.
- **Skipped Checks:**
  - `L2` Unit tests (`REDUNDANT`): Existing utility tests are unaffected.
  - `L4` Browser E2E (`LOW-VALUE`): Booting a headless browser to check static CSS padding adds high cost with no functional failure hypothesis.
- **E2E Verdict:** `UNNECESSARY`
- **Outcome:** L1 build passes cleanly; change is verified without wasting compute or tokens on E2E.
