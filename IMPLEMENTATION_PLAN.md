# Implementation plan — Codex builds, Claude reviews

Status: proposed. Each milestone is an independently reviewable change set, not a promise to finish all work in one agent run. Prioritize one complete vertical slice over broad scaffolding. The owner approves the baseline and each milestone before the next begins. Do not implement code beyond the authorized milestone.

## Delivery loop

1. Owner approves the milestone and any outstanding design decisions. Codex reads AGENTS.md and the referenced contracts, checks current Git state, and records scope/assumptions in PROGRESS.md.
2. Codex produces a short implementation sketch, writes acceptance tests or fixtures first where practical, implements the smallest sufficient behavior, runs tests and a real demo. Use subagents only for independent, bounded work.
3. Codex commits on a milestone branch and, when the owner asks, pushes it and opens a pull request, on which CI installs the project and runs its tests. Codex produces a handoff containing base/head SHAs, requirements, files changed, commands/results, demo output, limitations and open risks. No secrets or generated state in commits.
4. Claude evaluates that exact diff independently, against the shared requirements and the milestone's acceptance criteria, using evaluation methods and tests it develops separately from the implementation. It executes checks in a separate review worktree or disposable copy, may challenge the architecture as well as the code, and returns an evidence-backed findings report. It does not modify the implementation. Owner can request a repair round.
5. Codex fixes validated findings in follow-up commits, as described in AGENTS.md, and reruns checks; Claude evaluates the new SHA. Owner approves merge or explicitly accepts remaining risks. Update PROGRESS.md. No self-approval by implementing agent and no automatic merge.

## Milestones

| ID | Goal | Deliverable / observable demo | Review gate |
|---|---|---|---|
| M0 | Ratify contracts | Confirm existing repo, Python/tooling, the approved addendum (including owner decisions OD1–OD7 and verifiability requirements), test commands, MVP boundaries. Resolve any conflicting instructions; write ADR-0001 and initialize PROGRESS.md. | No product code before Claude's review and the owner's approval of the proposed baseline. |
| M1 | Durable room + collaboration | Installable package, SQLite migrations, blob storage, local CLI/application facade. Create room and members, send messages, create two artifacts, propose revision, inspect state/event history after restart. Conversation-only room closes without decision. | Isolation, unauthorized writes, immutability, dedupe, persistence tests. |
| M2 | Governed decisions | Decisions/proposals/ballots, freeze, chair/majority, receipt, revision apply with expected head, preserve dissent. Demo two open decisions plus ongoing conversation; stale application fails. | Deterministic mechanism tests, scope checks, no quorum/tie, double apply, rollback, exact-revision pinning. |
| M3 | Agents + concurrent execution | Runtime adapter and fake agents; independent sessions, actions/tasks/runs, bounded async scheduler, sealed assessment batches, resume/retry, budget tracking. Demo concurrent initial contributions and a governed revision while work continues. | Concurrency, private projection, retry/dedupe, cancel, budget and recovery tests. |
| M4 | Evaluation + quantitative governance | Typed rubric versions, criterion assessments, deterministic validator, proposal vs independent final evaluation, weighted scoring/Pareto, descriptive uncertainty/reliability diagnostics. Demo alternate architectures, pinned scores, decision receipt and independent validation. | Hard gates/missing scores/ties; frozen inputs; synthetic statistical oracle; invalid output does not imply success. |
| M5 | Rubric laboratory | Candidate population separate from evaluation dataset; import samples and split manifest; baseline candidate rubrics; RRD-inspired criterion decomposition and filtering, meta-evaluation, holdout. Demo on small labeled fixture with intentional deficiencies. | No sample leakage; preserve hard constraints; transparent estimation limits; compare simple baseline; label as inspired, not paper replication. |
| M6 | Real agents + client interface | One real runtime adapter (owner chooses), minimal REST/SSE if needed, scoped permissions, explicit local auth, examples and reproducible integration instructions. Demo a human/agent room with observable events, budgets and persisted output. | Fake runtime tests still offline; opt-in live test with recorded limits; transport parity and replay; no secrets or unapproved side effects. |
| M7 | Research extensions | Optional sample acquirers, experiment runner, external tool integration, policy comparisons, improved statistical estimators, GRP interoperability evaluation. RL only after suitable episodes/rewards/baselines exist. | Separate experiment protocols and empirical criteria; no automatic scope expansion. |

M1–M3 form the reusable collaboration MVP. M4–M5 form the scientific MVP. M6 makes it accessible with a real model and clients. A small real adapter may be pulled forward after M3 if owner chooses; avoid postponing the core quantitative demonstration indefinitely. At the M3/M5 gates, reconsider whether direct Python is sufficient or whether an existing SDK/GRP host would save work. This does not require a wholesale rewrite.

## Concrete first vertical slice (M1)

See [accepted ADR-0001](docs/adr/0001-incremental-host.md) for contract decisions and the [M1 implementation plan and acceptance checklist](docs/M1.md) for the proposed sequence and observable evidence. The owner accepted M0 with conditions on 2026-12-17.

- Create pyproject.toml, src/foreseen, tests, initial migration, `foreseen` CLI; declare Python 3.11+ including 3.15 and lock development dependencies. No framework-specific runtime dependency yet.
- Domain entities: Room, Member, Conversation, Message, Artifact, ArtifactRevision, Event, CommandRecord, Blob. Minimal logical identity (local owner/member). Host services enforce scope and actor. Initial artifact head may be assigned only by authorized initialization. Pending revisions do not update head.
- Application commands and queries: create room, join member, create conversation, send message with optional same-conversation reply, create artifact, propose revision, list/read room and journal, conclude. A pending revision may be recorded without a decision in M1; M2 associates it with formal proposals. Explicitly mark M1 decision/apply unsupported.
- Tests: fresh DB and migration; close/reopen DB; cross-room denied; duplicate command returns original; duplicate key mismatch fails; two independent artifacts; revision pending vs accepted; invalid base rejected; transaction rollback; blob integrity; conversation-only room with no artifact/decision. Run demo in temp directory and inspect output.
- Exit artifacts: test log, CLI transcript, sample DB schema/migration, updated README instructions and handoff. No UI, distributed bus, agent SDK, rubric generation, or external side effects yet.

## Requirements traceability

Mapping uses original numbers from FUNCTIONAL_REQUIREMENTS.md and the approved FR26–33 and OD1–OD7 from the addendum. A milestone can cover a minimal path without completing all extensions of a requirement. Deferred behavior must be explicit.

| Requirement(s) | First evidence | Remaining scope |
|---|---|---|
| 1,3,5,6,18 | M1 room, messages, artifact proposals, revisions, journal | richer inline annotations/review in M2/M3 |
| 9,24,25 | M2 competing proposals, receipts, conflict-safe application | mechanism catalog after M4 |
| 2,4,8,17,20,21 | M3 registered independent agents, bounded concurrent tasks, sealed batches | dynamic composition and external adapters M6/M7 |
| 7,22 | M3 scoped tool interface/evidence references | actual retrieval and durable expertise M6/M7 |
| 10,15,16,19,23 | M4 repeated governed workflow, scoped validation, stop/publication status | configurable convergence and richer meta-evaluation M5/M7 |
| 11–14 | M5 rubric development, controlled negative samples, refinement | paper-specific replication/advanced adversarial acquisition M7 |
| FR26–29 | M5 separate candidate/sample sets, pinned runs, empirical refinement | automated acquisition and robust calibration M7 |
| FR30 | M1 conversation-only, M2 concurrent decisions, M3 concurrent execution | persistent open-ended creative policies later |
| FR31 | M4 explicit observations, scoring/Pareto, uncertainty diagnostics | calibrated hierarchical models/decision theory M7 |
| FR32 | M3 bounded deterministic policy | adaptive/learned policies M7 |
| FR33 | M1 facade and event journal, M3 runtime adapter, M6 transport | GRP/MCP/A2A adapters M7 if justified |
| OD1–OD7, verifiability | [ADR-0001 mapping](docs/adr/0001-incremental-host.md) · M1 original objective and public inspection, M2 amendments/checkpoints/resumption/governance failures, M3 run inputs | M4 independent validation and failure labels, M5 sample sourcing, continued verification through M6 |

## Subagent strategy

One lead Codex agent owns architecture, merges, contracts and integration tests. Do not spawn agents to implement competing versions of the same core. Use subagents when interfaces have stabilized and work is disjoint: e.g. test fixtures/negative-path tests, one storage adapter, one pure mechanism, an independent documentation review. Assign exact file ownership and acceptance tests. Each subagent returns a diff and test result; lead integrates, checks shared invariants and reruns the full suite. Worktrees/branches are isolated; no concurrent writes to the same migration, schema or dependency lock. If subagents unavailable, lead performs the work sequentially. Claude's evaluation remains separate from Codex implementation, regardless of internal subagents.

## Testing strategy and commands

Use `python -m pytest` as baseline after installing the package in a virtual environment; add formatting/lint/type checks only after selecting and documenting tools. All regular CI tests offline and deterministic, temporary storage, fake clock/adapter where needed. Integration demo uses CLI or facade and checks persisted state, not just printed text. Opt-in live model tests separately marked, explicit budget and no provider credentials committed. Record exact command and exit status; never claim unrun tests passed. Each milestone's gating criteria are its review gate in the table above, plus the owner's decision on Claude's findings.
