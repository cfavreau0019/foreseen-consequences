# Foreseen Consequences — implementation handoff

The owner's guide to running the build: who reads what, and the prompts that move each milestone through implementation, evaluation and repair. The handoff documents are in the repository root. No source code exists yet.

## Shared documents (implementer and evaluator)

Read in this order: `FUNCTIONAL_REQUIREMENTS.md` and `SPECIFICATIONS.md` (functional baseline, requirements 1–25), `REQUIREMENTS_ADDENDUM.md` (approved FR26–FR33, owner decisions OD1–OD7 and verifiability requirements), `ARCHITECTURE.md` (logical design and Mermaid diagrams), `DOMAIN_MODEL.md` (entity/schema map and ER diagram), `INTERFACES.md` (API/event/runtime/mechanism contracts), `IMPLEMENTATION_PLAN.md` (staged roadmap, milestone acceptance criteria, requirement traceability). `PROGRESS.md` is the working ledger, accepted ADRs go in `docs/adr/`, and `RELATED_WORK.md` is the attribution starting point. `foreseen_consequences_workflow.drawio` is the original workflow pattern, not the mandatory state-driven architecture.

## Role-specific documents

- **Codex (implementer):** `AGENTS.md`.
- **Claude (independent evaluator):** `CLAUDE.md` and `EVALUATION.md`. These hold the evaluator's own methods, tests, scoring and verification procedures. Codex doesn't read them. Evaluation tests that must stay unseen are kept outside this repository.

The split is deliberate: both agents work from the same requirements and engineering standards, but the evaluation methods and tests are developed independently of the implementation.

## How evaluation runs (hybrid)

1. **Automatic first pass.** When Codex opens a pull request from a `milestone/…` branch, `.github/workflows/evaluator-first-pass.yml` runs Codex's tests, flags changes to protected documents, and has Claude skim the change. The result is posted as a pull request comment and a pass/fail check. It is a screen, not the evaluation.
2. **Full evaluation.** You paste the evaluation prompt below into a local Claude Code session. Claude works in a disposable checkout, runs its own and held-out tests, and returns a two-part findings report: Part 1 for Codex, Part 2 for you.

One-time setup for the first pass: install the Claude GitHub App on this repository (https://github.com/apps/claude) and add the repository secret `CLAUDE_CODE_OAUTH_TOKEN`, created with `claude setup-token`. Test it once with a throwaway `milestone/test` pull request.

## Prompts

Start with Codex:
> Read AGENTS.md and the shared documents. Perform M0 only: inspect the existing repository and reconcile the proposed architecture with the actual files; identify blocking contract decisions, record proposed ADR-0001, and prepare a short M1 implementation sketch and acceptance checklist. Push the milestone branch and open a pull request into master. Do not implement M1 until I approve.

Then Claude reviews M0 before you approve it:
> Independently review M0 from base <BASE_SHA> to head <HEAD_SHA>, following CLAUDE.md. Challenge the proposed ADR-0001, the M1 sketch and the acceptance checklist against the shared requirements, and return a findings report. Do not approve the milestone.

After approving M0:
> Implement M1 only according to AGENTS.md, the accepted architecture/ADR and IMPLEMENTATION_PLAN.md. Use the smallest sufficient vertical slice. Run the full offline acceptance suite and demo. Push the milestone branch and open a pull request into master. Return the exact commit SHA and milestone handoff; stop before M2.

Claude evaluates each implementation milestone (fill in the values):
> Independently evaluate M<N> from base <BASE_SHA> to head <HEAD_SHA>, following CLAUDE.md. Codex's handoff: <paste>. Run your checks in a disposable checkout and return a findings report. Do not edit source or tests. Do not approve the milestone.

To have Codex repair findings, forward Part 1 of the report as-is; it is written to be shared with Codex. Keep Part 2 to yourself.
> Address findings <IDs> from the evaluation report below, per AGENTS.md. Add a regression test for each fix, rerun the full suite and demo, push the new commits to the same branch, and return the new head SHA. Dispute any finding you believe is wrong, with evidence. <paste Part 1>

Then have Claude evaluate the new SHA, approve and merge yourself, and repeat for later milestones. Keep the evaluation and implementation contexts separate.
