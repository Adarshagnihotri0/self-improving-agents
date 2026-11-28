# Evidence-First: a reasoning kit for AI coding agents

[![CI](https://github.com/Adarshagnihotri0/governanceAI/actions/workflows/ci.yml/badge.svg)](https://github.com/Adarshagnihotri0/governanceAI/actions/workflows/ci.yml)

AI coding agents fail in a predictable way. They see a 500 error, guess a cause, and start editing. Or they get
a one-line config warning and write a three-page architecture proposal. The trouble isn't a lack of
intelligence. They apply one reasoning mode to every problem, and they state guesses with the same confidence
as facts.

This kit is a set of instructions, prompts, agents and templates you install into a repository. They make the
agent do three things:

1. **Classify the problem before solving it.** Debugging, architecture, configuration and research each get a
   different method.
2. **Size the decision.** A lint rule doesn't get the same process as a database migration.
3. **Earn its confidence.** No root cause without a stack trace, the failing line and the state at that line.
   Claims and their outcomes are logged, so overconfidence shows up as a number.

It is plain Markdown and YAML, with no runtime and no dependency. GitHub Copilot in VS Code reads it natively
(`.github/copilot-instructions.md`, `.github/prompts/`, `.github/agents/`). Claude Code, Cursor and others pick
it up from one line in their own instruction file.

## The method

### 1. Problem classification

| Problem | Signal | Method |
|---|---|---|
| Debugging | Something that worked is failing | Evidence Ladder |
| Architecture | Structure is being introduced or changed | OIR (Observe → Interpret → Recommend) |
| Configuration | A setting, flag or dependency | Observe → Change → Verify |
| Research | Understanding how something works | Collect evidence, then synthesise |

### 2. Evidence Ladder (debugging)

![Evidence hierarchy](docs/images/diagram3_evidence_hierarchy.png)

| Level | Evidence | Example |
|---|---|---|
| P0 | Stack trace | The exception before the framework rewrites it as a 500 |
| P1 | Failing line | `jwt-auth.guard.ts:26`, `super.canActivate()` |
| P2 | State at that line | The token in the header and what the parser received |
| P3 | Call path | Request → global guard → controller (never reached) |
| P4 | Root-cause theory | Comes last, never first |

The invariant: **no "ROOT CAUSE" until P0–P2 are observed.** Before that, a cause is labelled a hypothesis, and
the agent may hold at most two at once.

### 3. Decision Cost Filter (how much process)

![Decision cost filter](docs/images/diagram4_decision_cost_filter.png)

| Cost | Examples | Process |
|---|---|---|
| C0 trivial | Lint rule, `tsconfig` flag | Observe → act → verify. No write-up |
| C1 tactical | API tweak, runtime config | Light OIR |
| C2 architectural | New layer, service extraction | Full OIR with the template |
| C3 systemic | Cross-service contract | Full OIR plus a decision record |
| C4 irreversible | DB schema change, external contract | Full OIR, explicit assumptions and a decision record |

This filter works in both directions. It stops an agent from under-thinking a migration, and from over-thinking a
config flag.

### 4. OIR (architecture)

Every recommendation keeps five parts separate: **Observation** (what is in the code), **Interpretation** (what
it means), **Recommendation**, **Confidence** (a percentage, and what would change it) and **Assumptions**
(anything unverified that the recommendation depends on).

### 5. Calibration ledger

Each claim the agent makes is logged with its confidence and, later, whether it was right:

```
accuracy       = correct claims / total claims
overconfidence = claims marked ≥90% confident that turned out wrong (target: under 5%)
```

When accuracy drops or overconfidence rises, the drift-detection guide in `.github/governance/metrics/` says
which rule to tighten.

## What's in the kit

```
.github/
├── copilot-instructions.md   Entry point: classify, size, rules that always hold. Ends with a project-context section you fill in
├── governance/
│   ├── constitution/         Principles, problem classification, evidence ladder, cost filter, OIR, calibration
│   ├── templates/            Debugging report, OIR, architecture review, calibration ledger
│   ├── metrics/              Calibration metrics, drift detection, governance scorecard
│   └── examples/             Three worked cases (below)
├── agents/                   prp-analyst (read-only: observes and reports), prp-executor (edits behind test gates)
└── prompts/                  /prp-quick, /prp-story-create, /prp-decide, /prp-story-execute, /prp-execute, …
.ai/
├── README.md                 Integration guide for other agent tools
├── evidence-config.yml       How much each kind of evidence counts (integration test 5, runtime trace 4, unit test 3, grep match 2)
└── decision-records/         TEMPLATE.md for C3/C4 decisions
```

The prompts split the work between two agents on purpose. The **analyst** can only read. It runs
Observe → Explain → Decide and writes its findings to `.ai/`. The **executor** can edit, but only to carry out a
plan that already exists, and each step has to pass a test gate. An agent can't both reach a conclusion and act
on it in the same breath.

## Install

```bash
git clone https://github.com/Adarshagnihotri0/governanceAI.git
./governanceAI/install.sh /path/to/your-repo           # existing files are kept
./governanceAI/install.sh /path/to/your-repo --force   # overwrite them
```

Then fill in the **Project context** section at the end of `.github/copilot-instructions.md`: what the system
does, the invariants that must never break, and failure patterns you've seen before.

For tools other than Copilot, add one line to their instruction file (`CLAUDE.md`, `.cursorrules`, `AGENTS.md`):

```
Follow .github/copilot-instructions.md and the framework in .github/governance/ for every non-trivial change.
```

## Worked examples

| Example | Shows |
|---|---|
| [JWT guard returns 500](.github/governance/examples/jwt-guard-debugging.md) | Evidence Ladder. The first attempt skipped P0 and guessed. The write-up records what should have happened |
| [TypeScript deprecation warning](.github/governance/examples/typescript-config-fix.md) | C0. The right answer is to change one flag and verify, with no OIR |
| [Architecture decision](.github/governance/examples/architecture-decision.md) | Full OIR with confidence and assumptions |

### In a real project: Bhavishya

[`examples/bhavishya/`](examples/bhavishya/) is the kit as it ran on Bhavishya, an AI-gateway and
execution-diagnostics backend (NestJS, AWS Bedrock). It's the best place to see what the output looks like:

- [`copilot-instructions.md`](examples/bhavishya/copilot-instructions.md): a filled-in project-context section,
  with gateway invariants and ADRs.
- [`model-identity-fix/`](examples/bhavishya/model-identity-fix/): one full Observe → Explain → Decide run. The
  API reported three different model IDs (`/v1/models`, the response body, and the model actually invoked). The
  analyst traced each one to its source before anything was changed.
- [`decision-records/`](examples/bhavishya/decision-records/): DR-001 (derive the model field from a single
  source of truth) and DR-002 (execution-context observability), with rollback cost.

## Validation

```bash
python3 scripts/validate.py
```

The validator uses only the Python standard library. CI runs it on every push. It checks three things:

- Every relative link, and every kit path mentioned in the docs, points at a file that exists.
- Every prompt's `agent:` refers to an agent defined in `.github/agents/`.
- `install.sh` installs into an empty repository and is safe to re-run.
