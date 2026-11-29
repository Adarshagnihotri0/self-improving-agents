# Can coding agents improve their own engineering strategy?

[![CI](https://github.com/Adarshagnihotri0/self-improving-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/Adarshagnihotri0/self-improving-agents/actions/workflows/ci.yml)

An experiment run while building [Bhavishya](examples/bhavishya/), an AI-gateway backend (NestJS, AWS Bedrock).

**The question:** if an AI coding agent records how it reasoned, checks later whether it was right, and reviews
its own mistakes, can it come up with better strategies on its own while it works on a real project? Or do
the strategies always have to come from a person?

**Short answer so far:** yes, at least once. After a debugging run, the agent reviewed its own work, found the
step where its reasoning went wrong, and wrote the rule that now guards against it. No person supplied the rule.
What's still open is whether this scales: distilling strategies across many tasks without help was designed
but not yet built.

## Why ask it

Coding agents fail in a predictable way. They see a 500 error, guess a cause, and start editing. Or they get a
one-line config warning and write a three-page architecture proposal. They use one reasoning mode for every
problem, and they state guesses with the same confidence as facts. Writing better prompts by hand fixes one
case at a time. The experiment asked whether the agent could find and fix these patterns itself.

## The setup

A starting set of rules (the "constitution"), plus a feedback loop the agent works inside:

<p align="center"><img src="docs/images/feedback-loop.svg" alt="The loop: a task arrives, the agent classifies and sizes it, works by that type's method, logs every claim with a confidence, reviews the run (retrospective, calibration ledger, drift detection) and changes the rules the next task starts from. Observed once: in the JWT guard case the agent named a root cause before the stack trace, its review caught it, and it wrote the rule no ROOT CAUSE until P0-P2. Not built yet: pattern compression, automatic evidence capture, calibration across many tasks." width="100%"></p>

The starting rules:

| Problem | Method |
|---|---|
| Debugging | **Evidence Ladder.** P0 stack trace → P1 failing line → P2 state at that line → P3 call path → P4 theory, which comes last |
| Architecture | **OIR.** Observation, Interpretation, Recommendation, Confidence and Assumptions, each kept separate |
| Configuration | Observe → change → verify |
| Research | Collect evidence, then synthesise |

A **Decision Cost Filter** (C0 trivial to C4 irreversible) sets how much process a decision gets. A lint rule
gets none; a schema change gets full OIR and a decision record.

The work was split between two agents, so the one that reaches a conclusion isn't the one that acts on it:

- `prp-analyst` can only read. It runs Observe → Explain → Decide and writes to `.ai/`.
- `prp-executor` can edit, but only to carry out a plan that already exists, behind test gates.

## What happened

**1. Retrospectives found real process gaps.**
In the [JWT guard investigation](.github/governance/examples/jwt-guard-debugging.md), a gateway returned 500
on session tokens. The agent narrowed the fault correctly: request → before the controller → the global guard.
It also fixed the bug. But it declared a root cause before it had the guard's stack trace, and it kept
building the theory after finding evidence that weakened it. The retrospective scored the run and named the
gap: hypothesis discipline 6/10, overall B+.

**2. The agent turned its own mistake into a rule.**
From that retrospective, the agent wrote the rule: "No ROOT CAUSE until P0–P2 are observed; before that it's a
hypothesis, at most two at a time." It is now the core invariant of the
[evidence ladder](.github/governance/constitution/evidence-ladder.md), and the JWT case is the worked example
both there and in [drift detection](.github/governance/metrics/drift-detection.md). This is the result the
experiment was looking for: a mistake, the agent's own diagnosis of it, and a better strategy, with no person
in between.

**3. Evidence rules alone push toward over-analysis.**
Rules that demand evidence and confidence for every claim also tempt an agent to give a config warning the full
architecture treatment. The [config-fix example](.github/governance/examples/typescript-config-fix.md) works
out what that would cost (about 10× the effort for a one-flag change). That is why the Decision Cost Filter
exists: C0 changes are observe, act, verify, and nothing more.

**4. A full Observe → Explain → Decide run.**
In [`model-identity-fix/`](examples/bhavishya/model-identity-fix/), the API reported three different model IDs:
`/v1/models`, the response body, and the model actually invoked. The analyst traced each one to its source
before anything changed. The fix was recorded as
[DR-001](examples/bhavishya/decision-records/DR-001-model-field-derivation.md): derive the field from one
source of truth.

## What isn't answered yet

- **Distilling strategies without help.** Pattern compression (three or more similar decisions → a reusable
  pattern in `.ai/patterns/`) is specified in [`evidence-config.yml`](.ai/evidence-config.yml), but it never
  triggered. There are two decision records, and the threshold is three.
- **Automatic evidence capture.** Feeding CI results, coverage and git history into `.ai/auto/` was designed,
  but the workflow and scripts it describes were never written.
- **Calibration over time.** The ledger and its formulas exist in
  [`templates/calibration-ledger.md`](.github/governance/templates/calibration-ledger.md), but not across
  enough tasks to show a trend:
  `accuracy = correct claims / total claims`, and overconfidence is the share of claims marked ≥90% confident
  that turned out wrong.

The next step that would answer the question: run the loop across a few dozen tasks, then compare the rules
the agents propose with the ones a person wrote.

## Run it yourself

The rules, prompts and templates install into any repository. GitHub Copilot in VS Code reads them natively;
other agents follow one line in their instruction file.

```bash
git clone https://github.com/Adarshagnihotri0/self-improving-agents.git
./self-improving-agents/install.sh /path/to/your-repo           # existing files are kept
./self-improving-agents/install.sh /path/to/your-repo --force   # overwrite them
```

Then fill in the **Project context** section at the end of `.github/copilot-instructions.md`. For Claude Code,
Cursor and others, add this to `CLAUDE.md`, `.cursorrules` or `AGENTS.md`:

```
Follow .github/copilot-instructions.md and the framework in .github/governance/ for every non-trivial change.
```

```
.github/copilot-instructions.md   Entry point: classify, size, the rules that always hold
.github/governance/constitution/  Principles, classification, evidence ladder, cost filter, OIR, calibration
.github/governance/templates/     Debugging report, OIR, architecture review, calibration ledger
.github/governance/metrics/       Calibration metrics, drift detection, scorecard
.github/agents/  .github/prompts/ The two agents and the /prp-* prompts that drive them
.ai/                              Decision-record template, evidence weights, pattern format
examples/bhavishya/               The project the experiment ran on
```

## Validation

```bash
python3 scripts/validate.py
```

CI runs this on every push. It uses only the Python standard library and checks three things:

- Every link and every kit path in the docs points at a file that exists.
- Every prompt's `agent:` names an agent defined in `.github/agents/`.
- `install.sh` installs into an empty repository and is safe to re-run.
