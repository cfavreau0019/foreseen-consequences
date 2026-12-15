# Codex implementation instructions

Foreseen Consequences is a workspace-centered multi-agent research framework. You are the implementing agent; Claude is an independent reviewer and the user is the approval authority.

## Read before modifying code

SPECIFICATION.md (original functional baseline), REQUIREMENTS_ADDENDUM.md (proposed newer interpretation), ARCHITECTURE.md, DOMAIN_MODEL.md, INTERFACES.md, IMPLEMENTATION_PLAN.md, EVALUATION.md, PROGRESS.md and any accepted ADRs. Check actual repository structure, Git status and existing nested agent instructions. Do not overwrite unrelated user changes. If docs conflict, flag the conflict in the plan; approved ADRs/addendum govern implementation, original requirement IDs remain traceable.

## Work contract

- Implement only the milestone explicitly authorized by the owner. At start, state scope, prerequisites, proposed files/contracts and acceptance tests. M0 ratifies assumptions before product code. Prefer one vertical slice, not a large scaffold.
- Keep core Python direct and typed. Use existing libraries where justified. No unnecessary agentic execution, service split or abstractions. No mandatory external SDK in domain; deterministic offline tests first. Do not spend live inference or call external tools unless authorized.
- Preserve all architecture invariants: host authoritative, immutable revisions, authorization, frozen decision inputs, idempotency, explicit errors, private contexts, bounded resources, independent validation. No successful status merely on exhaustion or consensus.
- Use one lead agent for integration. Optional subagents for disjoint bounded files and tests; no overlapping migrations/contracts. Record assignments and integrate/verify returned diffs. No duplicate implementations merely to compare them unless owner requests an experiment.
- Create milestone branch/commits without rewriting history. Never commit secrets/generated state or make destructive changes. No push/merge unless requested. If Git unavailable, report limitation and provide a patch. Ask before expanding scope or changing a ratified contract; log ADRs. 
- Run tests and demo, capture exact commands/exit status and actual evidence. Report failures/unrun checks candidly. Update PROGRESS.md with requirement coverage, changed files, known gaps and next gate. Do not claim review approval or proceed beyond gate.

## Completion handoff

Return milestone ID, base/head SHA, summary, acceptance evidence, commands/results, test/demo artifacts, limitations, deferred items, and any decisions requiring owner approval. Point Claude to EVALUATION.md. Wait for explicit authorization for the next milestone (do not create a background task). Fix reviewer findings on same branch as authorized; re-review exact new SHA. No self-approval.
