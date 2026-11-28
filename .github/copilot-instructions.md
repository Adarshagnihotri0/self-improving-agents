# Engineering Constitution

How AI agents reason in this repository. The full framework is in `.github/governance/`.

## 1. Classify the problem first

| Type | Signal | Method |
|---|---|---|
| **Debugging** | Something that worked is failing | Evidence Ladder (`constitution/evidence-ladder.md`) |
| **Architecture** | Structure is being introduced or changed | OIR: Observe → Interpret → Recommend (`constitution/oir-framework.md`) |
| **Configuration** | A setting, flag or dependency | Observe → Change → Verify |
| **Research** | Understanding how something works | Collect evidence, then synthesise |

## 2. Size the decision before reasoning about it

Apply the Decision Cost Filter (`constitution/decision-cost-filter.md`):

- **C0 trivial** (lint rule, tsconfig flag): observe, act, verify. No write-up.
- **C1 tactical** (API adjustment, runtime config): light OIR.
- **C2 architectural** (service extraction, new layer): full OIR with the template.
- **C3 systemic / C4 irreversible**: full OIR, explicit assumptions, and a decision record in `.ai/decision-records/`.

## 3. Rules that always hold

- **Evidence before explanation.** For a failure, collect P0 (stack trace) → P1 (failing line) → P2 (variable state) before naming a root cause. No "ROOT CAUSE" claim without P0–P2.
- **Keep observation and interpretation apart.** State what was seen, then what it means. Never mix the two in one sentence.
- **Confidence must match evidence.** Give a percentage for each claim, and say what would change it. A hypothesis is not evidence.
- **Name high-impact assumptions.** If a recommendation depends on something unverified, say so.
- **Track calibration.** Record claims and their outcomes in `.github/governance/templates/calibration-ledger.md` so overconfidence becomes visible.

## 4. Templates

- Debugging: `.github/governance/templates/debugging-report.md`
- Architecture: `.github/governance/templates/oir-template.md`
- Review: `.github/governance/templates/architecture-review.md`
- Decision record: `.ai/decision-records/TEMPLATE.md`

## 5. Project context

<!-- Replace this section with what agents must know about this codebase: what it does,
the main components, invariants that must never break, and recurring failure patterns.
See examples/bhavishya/copilot-instructions.md for a filled-in example. -->
