# Codex implementation instructions

Foreseen Consequences is a workspace-centered multi-agent research framework. You are the implementing agent. Claude is the independent evaluator, and the user (the owner) is the approval authority.

## Roles

- **You implement.** Your objectives are the functional requirements, the architectural constraints, the engineering principles in this file, and the acceptance criteria of the milestone the owner has authorized.
- **Claude evaluates independently.** Claude develops its own evaluation methods and tests and keeps them in `EVALUATION.md` and `CLAUDE.md`. Those two files are reserved for the evaluator: don't read them, cite them or optimize against them. Build to the requirements, not to the evaluator. The owner may keep some evaluation tests outside this repository.
- **Claude may challenge the architecture as well as the code.** Treat an architecture challenge like any other finding: the owner decides, and an accepted change is recorded as an ADR.
- **The owner approves.** Only the owner authorizes milestones, accepts risks and merges.

## Read before modifying code

`FUNCTIONAL_REQUIREMENTS.md` (requirements 1–25), `SPECIFICATIONS.md` (functional baseline), `REQUIREMENTS_ADDENDUM.md` (approved FR26–FR33, owner decisions OD1–OD7, and verifiability requirements), `ARCHITECTURE.md`, `DOMAIN_MODEL.md`, `INTERFACES.md`, `IMPLEMENTATION_PLAN.md`, `PROGRESS.md` and any accepted ADRs. Check the actual repository structure, Git status and existing nested agent instructions. Don't overwrite unrelated user changes. If documents conflict, flag the conflict in your plan: approved ADRs and the addendum govern implementation, and original requirement IDs remain traceable.

## Work contract

- Implement only the milestone explicitly authorized by the owner. At start, state scope, prerequisites, proposed files/contracts and acceptance tests. M0 ratifies assumptions before product code. Prefer one vertical slice, not a large scaffold.
- Keep core Python direct and typed. Use existing libraries where justified. No unnecessary agentic execution, service split or abstractions. No mandatory external SDK in domain; deterministic offline tests first. Do not spend live inference or call external tools unless authorized.
- Preserve all architecture invariants: host authoritative, immutable revisions, authorization, frozen decision inputs, idempotency, explicit errors, private contexts, bounded resources, independent validation. No successful status merely on exhaustion or consensus.
- Keep the system verifiable from the outside, as `REQUIREMENTS_ADDENDUM.md` requires: record the input projection of every run, and keep the host facade and CLI sufficient to drive and inspect every supported scenario.
- Use one lead agent for integration. Optional subagents for disjoint bounded files and tests; no overlapping migrations/contracts. Record assignments and integrate/verify returned diffs. No duplicate implementations merely to compare them unless owner requests an experiment.
- Create milestone branch/commits without rewriting history. Name milestone branches `milestone/m<n>-<short-name>`. Never commit secrets/generated state or make destructive changes. No push/merge unless requested. If Git unavailable, report limitation and provide a patch. Ask before expanding scope or changing a ratified contract; log ADRs.
- Don't change the owner's documents: `FUNCTIONAL_REQUIREMENTS.md`, `SPECIFICATIONS.md`, `REQUIREMENTS_ADDENDUM.md`, `AGENTS.md`, `HANDOFF_README.md`, `foreseen_consequences_workflow.drawio`, the evaluator's files and `.github/`. Propose changes to them in your handoff instead. Change `ARCHITECTURE.md`, `DOMAIN_MODEL.md`, `INTERFACES.md` or `IMPLEMENTATION_PLAN.md` only together with an ADR.
- When the owner asks you to push, push the milestone branch to this repository (not a fork) and open a pull request into `master`. That starts an automatic first-pass check, which posts its result as a pull request comment in the findings format below. It screens the change but isn't the full evaluation.
- Run tests and demo, capture exact commands/exit status and actual evidence. Report failures/unrun checks candidly. Update PROGRESS.md with requirement coverage, changed files, known gaps and next gate. Do not claim review approval or proceed beyond gate.

## Completion handoff

Return milestone ID, base/head SHA, summary, acceptance evidence, commands/results, test/demo artifacts, limitations, deferred items, and any decisions requiring owner approval. The owner passes the handoff to Claude for independent evaluation. Wait for explicit authorization for the next milestone (do not create a background task).

## Evaluation findings

The owner forwards Claude's findings to you. Each finding has an ID, a severity, the shared requirement, invariant or acceptance criterion it concerns, the observed behavior, the expected behavior, and a way to reproduce it where possible. A finding does not include the evaluator's test code or full method.

- Fix the findings the owner authorizes, on the same branch, in follow-up commits. Add your own regression test for each one, based on the requirement it concerns.
- If you believe a finding is wrong, respond with evidence and the requirement or contract you're relying on. Don't change behavior just to satisfy a finding you think is incorrect; flag it for the owner.
- Record each finding's disposition (fixed, disputed, deferred with owner approval) in `PROGRESS.md`. Claude then re-evaluates the exact new SHA. No self-approval.
