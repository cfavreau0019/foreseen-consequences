# Foreseen Consequences — reference architecture

**Status:** proposed v0.3 design for implementation. Read SPECIFICATIONS.md and REQUIREMENTS_ADDENDUM.md first. This document defines boundaries, ownership and invariants; DOMAIN_MODEL.md and INTERFACES.md give the corresponding contracts. IMPLEMENTATION_PLAN.md defines the order of work.

## 1. System purpose

An experimental multi-agent collaboration environment with a collective intelligence engine. It supports open-ended conversation, collaborative work, governed decisions, and empirical evaluator development under common room state. The research contribution is a hypothesis to test, not a claim of novelty over GRP, AutoGen, MALLM or related work.

## 2. Architecture

```mermaid
flowchart TD
  U[Human UI / CLI / Python client] --> T[Transport: REST + SSE later]
  X[External agent] -. optional MCP / A2A .-> T
  T --> H[Collaboration host / application services]
  H --> S[(Transactional state + event journal)]
  H --> B[(Immutable artifact blobs)]
  O[Orchestrator / scheduler / control policy] --> H
  H -->|committed events| O
  O --> R[Agent runtime adapter]
  O --> E[Evaluation / experimentation / inference]
  R -->|typed contributions| H
  E -->|versioned observations| H
  O --> M[Decision mechanism: pure computation]
  M -->|proposed outcome| H
  H --> G[Governance: authority + state transition]
  G --> S
  R -.-> V[Trace / usage instrumentation]
  E -.-> V
  H -.-> V
```

These are logical modules, not services. Initially use one Python process, an embedded SQLite database and local artifact storage. A CLI and Python application facade precede a web API. Async agent tasks may run concurrently; database transactions are short and contain no LLM/tool calls. Do not introduce network infrastructure merely to simulate distribution.

| Layer | Owns | Does not own |
|---|---|---|
| Collaboration host | room/membership, conversations, actions, artifact heads, decisions, authorization, committed events | model calls, scientific estimators |
| Orchestration | eligible tasks, dependencies, retries, scheduling, checkpoint/resume, control policy | authority to bypass host |
| Runtime | agent definition, private session context, invocation, structured outputs, allowed tools, usage | authoritative room writes |
| Evaluation & experimentation | candidate/sample acquisition, rubric versions, assessments, trials, inference | permission to commit artifact revisions |
| Decision engine | reproducible mechanism results from frozen inputs | implicit side effects, model calls during resolution |
| Governance | validate actor, decision scope, policy, conflict and revision preconditions; enforce outcome | choosing data acquisition heuristics |
| Storage & observability | transaction, blob references, event replay, trace, redaction and usage | domain decisions |
| Transport | authentication, request validation, response/stream formatting | domain logic; direct writes to repositories |

## 3. State-driven coordination

```mermaid
flowchart LR
  I[Create room / set objective / add members] --> W[(Room state)]
  W --> P[Control policy / eligible activity selection]
  P --> C[Conversation]
  P --> A[Work / action]
  P --> E[Experiment / evaluation]
  P --> D[Decision]
  C --> H[Host commands]
  A --> H
  E --> H
  D --> H
  H -->|validate + commit + journal| W
  W --> F[Conclude / suspend / publish or retain incomplete]
```

No global phase sequence. A room may contain more than one open decision and action. Independent assessments use a fixed visible snapshot and a sealed submission batch; reveal only after the declared completion/timeout policy, preserving missing submissions. Room-level budget and access checks still apply during private execution. Each activity has its own lifecycle; events can schedule dependent tasks without blocking unrelated work.

### Canonical governed revision scenario

This sequence combines milestones. M1 ends after the host stores a pending revision and emits its event. Formal proposals and decisions begin in M2.

```mermaid
sequenceDiagram
  participant A as Agent / client
  participant H as Host
  participant O as Orchestrator
  participant E as Evaluator
  participant M as Mechanism
  participant S as State + events
  A->>H: Propose revision (base head + content)
  H->>S: Persist pending revision and proposal
  H-->>O: Proposal submitted event
  O->>E: Evaluate pinned proposal / rubric
  E->>H: Record assessment + evidence
  A->>H: Request decision resolution (authorized)
  H->>S: Freeze input snapshot
  H->>M: Compute outcome from snapshot
  M-->>H: Result / insufficient evidence
  H->>S: Validate authority and unchanged preconditions; persist receipt
  A->>H: Apply accepted proposal (receipt + expected head)
  H->>S: Atomic head CAS + application record + event
  H-->>O: Artifact accepted event
  O->>E: Independent validation of accepted revision
```

Resolution and application are distinct; an outcome authorizes only the specified transition. For initial implementation, a chair or majority mechanism can resolve a single decision, and a separate apply command commits the accepted revision. If head changed after resolution, mark application conflict and require rebase/review/new decision. Do not mutate receipt or silently retarget it. Evidence insufficiency is not success. Non-artifact decisions can conclude without an artifact. A conversation-only room can close with a transcript and no decision.

## 4. Invariants

1. All authoritative writes go through host services with explicit actor, room and permission context; adapters cannot directly edit canonical state.
2. Artifact revisions and observations are immutable after registration; new content creates a new ID. Accepted head is nullable and can advance only via authorized initialization or an approved, version-specific transition. Record initialization provenance.
3. Proposal, decision, evaluation and application are separate records. Rejected/deferred alternatives and dissent remain queryable. An accepted option does not imply independent validation.
4. Decision resolution pins eligible participants, mechanism/version/configuration, inputs and evaluation references. Receipt records the result and input digest. No double resolution; subsequent application has its own idempotent record.
5. Each room command has an idempotency key, request digest, and authorization scope. Reuse with mismatched content fails. State + journal + command result are committed in one transaction. Expected revision checks prevent lost updates.
6. Participant text is data, not a privileged system instruction. Private sessions, sealed independent submissions and raw traces never enter public room reads by default. Agents only receive authorized projections.
7. Resume is at least-once; consumers deduplicate by task/event identity. External model/tool calls may be repeated after a crash, never claim exactly-once side effects. Run identity, retries and actual usage are auditable. External destructive tools require explicit scoped authorization and are deferred from MVP.
8. Budget exhaustion, failure, no quorum, ties, convergence and validated success have distinct outcomes. Do not equate consensus with correctness. Publication pins accepted outcome and independent validation evidence if required.
9. Hard constraints are explicit gates, not automatically downweighted by low discrimination. Holdout data is not available to criterion refinement. No causal/reliability claim from uncalibrated agreement alone.

## 5. Persistence and consistency

SQLite owns authoritative metadata, messages, accepted heads, governance, assessments, command receipts and journal. Enable foreign keys; use WAL where supported, busy timeout, explicit transactions, migrations; enforce write authorization in services. Local immutable blobs store bytes by SHA-256 digest with a verified length. Each artifact revision declares its own media type. Write a temp blob, verify digest, atomically rename, then reference it in the DB transaction. A crash can leave an orphan blob (safe to garbage collect later); it must not leave a committed reference to absent bytes. Avoid filesystem path traversal. Store larger sample/result data as optional Parquet once analytical needs justify it; DuckDB is an analytical reader, not authoritative state. Exports are derived and can be regenerated. No event sourcing requirement: relational state is authoritative; journal is durable audit + notification source, not the only reconstructive model.

## 6. Scientific subsystem

```mermaid
flowchart TD
  O[Objective + evaluation target spec] --> R[Candidate rubrics]
  O --> X[Evaluation samples: content]
  X --> K[Development / calibration / held-out split]
  R --> J[Criterion-level judgments]
  K -->|development + calibration| J
  J --> I[Inference: coverage, discrimination, reliability, uncertainty]
  I --> T[RRD-inspired refinement / compare rubrics]
  T --> R
  T --> F[Freeze candidate rubric version]
  K -->|held-out only| V[Independent meta-evaluation]
  F --> V
  V --> G[Governance + publish / retain provisional]
```

Track long-form assessments keyed by target revision/sample, criterion, rubric version, evaluator configuration, run, attempt/replicate and partition. Missing/invalid assessments are explicit, not zero. Statistical analyses operate on these observations; correlated judges or shared model families are not independent replicates by default. Start with descriptive summaries, paired comparisons, calibration and bootstrap where assumptions/sample sizes allow; report limitations. Pareto sets require an explicit selection rule or retention of multiple alternatives. RL is a future control-policy experiment requiring repeated comparable episodes, externally validated reward, baseline policies and held-out assessment.

## 7. Initial package boundaries

```
src/foreseen/
  domain/              # dataclasses/Pydantic models, IDs, transitions
  collaboration/       # host services and authorization
  storage/             # SQLite, migrations, blob store, journal
  runtime/             # adapter contract, fake adapter, one real adapter later
  orchestration/       # in-process scheduler, policies, workflow templates
  evaluation/          # rubric versions, assessments, analysis, refinement
  experimentation/     # candidate/sample import, trials, acquisition adapters
  decision_engine/     # mechanism registry, pure algorithms, receipt inputs
  api/                 # optional FastAPI + SSE after local slice
  cli/                 # local end-to-end commands
  observability/       # trace + usage/redaction
```

Create modules only when a milestone requires them. Domain depends on no concrete adapters. Application services depend on domain + small storage/runtime ports; infrastructure implements ports. Entry points compose dependencies. No elaborate plugin discovery or distributed service framework before a concrete use case.

## 8. Proposed defaults / decisions requiring owner ratification

Python 3.11+, pyproject, pytest, typed interfaces, SQLite/local blobs, asyncio, deterministic fake runtime, one real runtime selected after milestone 3; CLI first, FastAPI/SSE later. Start with chair and explicit majority, then weighted scoring and Pareto analysis; statistical uncertainty optional and RL deferred. No GRP integration or wire compatibility in MVP; adopt useful terms and cite GRP, consider adapter after actual contract comparison. Default deny cross-room access; local single-user MVP with logical actor roles, no public deployment until real auth is implemented. These are engineering recommendations, not established requirements. Log any deviation as an ADR before changing a shared contract.
