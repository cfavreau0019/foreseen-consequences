# Foreseen Consequences — implementation handoff

The owner's guide to running the build: who reads what, and the prompts that move each milestone through implementation, evaluation and repair. The handoff documents are in the repository root. No source code exists yet.

## Shared documents (implementer and evaluator)

Read in this order: `FUNCTIONAL_REQUIREMENTS.md` and `SPECIFICATIONS.md` (functional baseline, requirements 1–25), `REQUIREMENTS_ADDENDUM.md` (approved FR26–FR33, owner decisions OD1–OD7 and verifiability requirements), `ARCHITECTURE.md` (logical design and Mermaid diagrams), `DOMAIN_MODEL.md` (entity/schema map and ER diagram), `INTERFACES.md` (API/event/runtime/mechanism contracts), `IMPLEMENTATION_PLAN.md` (staged roadmap, milestone acceptance criteria, requirement traceability). `PROGRESS.md` is the working ledger, accepted ADRs go in `docs/adr/`, and `RELATED_WORK.md` is the attribution starting point. `foreseen_consequences_workflow.drawio` is the original workflow pattern, not the mandatory state-driven architecture.

## Role-specific documents

- **Codex (implementer):** `AGENTS.md`.
- **Claude (independent evaluator):** the evaluation method, checks, held-out cases and reports are kept in a private repository, not here. `CLAUDE.md` here only covers Claude sessions doing document work in this repository at your request.

The split is deliberate: both agents work from the same requirements and engineering standards, but the evaluation methods and tests are developed independently of the implementation, where Codex can't see them.

## How a milestone is checked

1. **CI on the pull request** (`.github/workflows/milestone-ci.yml`). It installs the project on Linux with the Python version the project declares, runs Codex's tests, and on `milestone/` branches fails if a document only you change was modified. It holds no secrets. It isn't the evaluation.
2. **Independent evaluation.** You start it in the private evaluation repository with the project, milestone, base and head commits, and Codex's handoff. You get a two-part report: Part 1 to forward to Codex, Part 2 for you.

Codex's pull requests are opened under your GitHub account, so GitHub can't require your approval of them separately. Before merging, check the CI result and look at the list of changed files yourself.

## Prompts

Start with Codex:
> Read AGENTS.md and the shared documents. Perform M0 only: inspect the existing repository and reconcile the proposed architecture with the actual files; identify blocking contract decisions, record proposed ADR-0001, and prepare a short M1 implementation sketch and acceptance checklist. Push the milestone branch and open a pull request into master. Do not implement M1 until I approve.

Then have Claude review M0 in the evaluation repository before you approve it.

After approving M0:
> Implement M1 only according to AGENTS.md, the accepted architecture/ADR and IMPLEMENTATION_PLAN.md. Use the smallest sufficient vertical slice. Run the full offline acceptance suite and demo. Push the milestone branch and open a pull request into master. Return the exact commit SHA and milestone handoff; stop before M2.

Then start Claude's evaluation of the milestone in the evaluation repository, giving it the base and head commits and Codex's handoff.

To have Codex repair findings, forward Part 1 of the report as-is; it is written to be shared with Codex. Keep Part 2 to yourself.
> Address findings <IDs> from the evaluation report below, per AGENTS.md. Add a regression test for each fix, rerun the full suite and demo, push the new commits to the same branch, and return the new head SHA. Dispute any finding you believe is wrong, with evidence. <paste Part 1>

Then have Claude evaluate the new SHA, approve and merge yourself, and repeat for later milestones. Keep the evaluation and implementation contexts separate.
