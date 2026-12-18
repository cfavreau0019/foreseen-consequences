# Domain model and persistence contract

Proposed implementation contract. See ARCHITECTURE.md for invariants and IMPLEMENTATION_PLAN.md for staged scope. Names here are logical entities, not a mandate to create all tables in milestone 1. All durable IDs are opaque strings; timestamps UTC; enum values stable; all mutable aggregates have a version for optimistic concurrency. Explicit foreign keys and room-scoped queries are required. Nullable references must be intentional. Store structured values as validated JSON where normalizing them provides no benefit. Schema migrations must be ordered and testable.

## Identity and collaboration

| Entity / table | Key fields beyond ID | Ownership / relationships |
|---|---|---|
| Principal | display_name, kind | actor on whose behalf work occurs |
| AgentDefinition | name, instructions, runtime_key, model_config, tool_allowlist, definition_version | immutable version of reusable configuration; secret references only |
| Agent | definition_id, principal_id, name | identifiable instance; may be a member of many rooms |
| Room | objective, constraints, policy, status, version, created_by | Human creator is the owner principal. Preserve objective version 1 separately from the mutable room version |
| Member | room_id, principal_id or agent_id, roles, status | unique actor membership in room; logical authority |
| Conversation | room_id, name, visibility, status | many per room; optional |
| Message | conversation_id, member_id, body, reply_to_id nullable, visibility, created_at | Immutable. Public `reply_to` references a visible parent in the same conversation and room |
| Action | room_id, description, assignee_member_id, dependencies, status, expected_outputs, version | collaborative unit of work; may generate multiple tasks |
| Artifact | room_id, name, kind, accepted_revision_id nullable, version | independent of actions; multiple per room |
| ArtifactRevision | artifact_id, base_revision_id nullable, blob_digest, media_type, size, author_id, created_at | immutable bytes + provenance; M1 pending revisions leave the head unchanged. M2 can attach proposals to exact revisions |
| Review | revision_id, member_id, verdict, body, created_at | applies to exact revision; does not change head |
| IndependentBatch | room_id, scope_ref, visible_snapshot_id, participants, deadline, reveal_policy, status | isolates submissions; reveal auditable |
| IndependentSubmission | batch_id, member_id, payload_ref, status | withheld from peers until authorized reveal |

## Decisions and governance

| Entity / table | Key fields beyond ID | Ownership / relationships |
|---|---|---|
| Decision | room_id, question, mechanism_key, mechanism_config, governance_policy, status, version | independent lifecycle; alternatives scoped here |
| Proposal | decision_id, proposer_member_id, description, target_ref, base_revision_id nullable, proposed_revision_id nullable, status | references exact proposed change or non-artifact option |
| Ballot | decision_id, member_id, option_preferences, submitted_at | one effective ballot per voter at freeze; log replacement history if permitted |
| DecisionInput | decision_id, input_version, frozen_options, eligible_members, ballot_refs, assessment_refs, constraints, digest | immutable snapshot at resolution, deterministic ordering |
| Outcome | input_id, mechanism_key/version, status, selected_proposal_ids, rationale, diagnostics | pure mechanism output; unresolved/tie/no-quorum are explicit |
| Receipt | decision_id, input_id, outcome_id, authorized_by, policy_version, created_at, digest | immutable resolution record; not a claim of cryptographic signing |
| Application | receipt_id, proposal_id, artifact_id nullable, expected_head, result, created_at | records successful application or conflict; unique successful application per authorized transition |

## Execution and coordination

| Entity / table | Key fields beyond ID | Ownership / relationships |
|---|---|---|
| Session | room_id, member_id, runtime_key, external_session_ref, status, private_context_ref | private runtime state; not room transcript |
| Task | room_id, action_id nullable, member_id, kind, input_ref, dependency_ids, status, dedupe_key, attempt_count | scheduler unit, may execute without an action for housekeeping |
| Run | task_id, session_id, attempt, adapter_key, pinned_config, status, output_ref, error, usage | records each invocation and retry |
| Checkpoint | task_id or workflow_run_id, state_ref, schema_version | resume state; optional until needed |
| WorkflowRun | room_id, workflow_key/version, config, status | reusable orchestration pattern; optional until multiple patterns |
| ResourceBudget | room_id, limit_kind, limit_value, reserved, consumed, version | atomic reserve/settle/release; track unknown provider usage conservatively |

## Evaluation and experimentation (later milestones)

| Entity / table | Key fields beyond ID | Ownership / relationships |
|---|---|---|
| Candidate | room_id, objective_ref, content_ref, origin, parent_candidate_id, generation_run_id | possible answer to room objective; may link artifact revision |
| SampleSpec | room_id, target_task, population_scope, acquisition_plan, partition_policy, quality/reference requirements | specifies content that an evaluator will judge |
| EvaluationDataset | sample_spec_id, dataset_version, manifest_digest, provenance | immutable manifest; version changes create new row |
| Sample | dataset_version_id, stable_source_id, content_ref, split, provenance, label_or_reference nullable | content distinct from rubric candidates; grouped split to avoid leakage |
| RubricVersion | rubric_artifact_revision_id, schema_version, criteria, aggregation_config, status | immutable; criteria have stable IDs within a version and lineage between versions |
| Criterion | rubric_version_id, criterion_key, definition, scale, kind, weight, lineage | hard_gate, scored, diagnostic; explicit direction and missing policy |
| EvaluatorDefinition | kind, version, prompt_or_code_ref, model_config, output_schema | pinned configuration, may be deterministic or agent-backed |
| EvaluationRun | target_scope, rubric_version_id nullable, evaluator_version_id, dataset_version_id nullable, purpose, status | purposes proposal, deliverable, calibration, holdout, meta |
| Assessment | evaluation_run_id, target_ref, criterion_key nullable, replicate, score nullable, verdict, evidence_refs, status, rationale | long form; uniqueness per run/target/criterion/replicate, preserve invalid/missing |
| Experiment | room_id, hypothesis, protocol_ref, status, planned_trials, seed | commissioned work, not merely a discussion |
| Trial | experiment_id, parameters, run_ref, status | execution instance |
| Observation | trial_id, metric, value, unit, evidence_ref | immutable measurement |
| InferenceResult | input_refs, estimator/version, parameters, assumptions, results, uncertainty, limitations | pin data and algorithm; can be decision input |
| MetaEvaluation | rubric_version_id, dataset_version_id, evaluation_run_refs, inference_refs, validation_status | may compare rubrics; distinct from content assessment |

Use validated discriminated references for target types (artifact_revision, proposal, candidate, sample, decision, etc.). Do not leave unconstrained polymorphic foreign keys as silent integrity holes: service validates existence, room scope and type in transaction; prefer direct FKs for common paths. Keep rubric and artifact revisions linked, rather than maintaining two independent editable rubric truths.

## Infrastructure

| Entity | Required data |
|---|---|
| Event | event_id, room_id, sequence, type, schema_version, actor_id, correlation_id, causation_id nullable, occurred_at (UTC), visibility, payload |
| CommandRecord | actor_id, room_scope, idempotency_key, request_digest, response, event_ids, created_at |
| Blob | digest, size, storage_ref (derived from digest). Media type belongs to ArtifactRevision |
| Trace / Span | trace_id, span_id, parent_id, run_id, timestamps, status, redacted attributes |

Unique `(room_id, sequence)` allocated transactionally. Journal replay sorted by sequence; cursor is exclusive, filtered by visibility; clients must not assume contiguous visible sequence. Command dedupe scope `(actor_id, room_scope, idempotency_key)`, including special scope for room creation. Durable task dedupe separate from command dedupe.

## Relationships

```mermaid
erDiagram
  ROOM ||--o{ MEMBER : contains
  AGENT_DEFINITION ||--o{ AGENT : configures
  AGENT o|--o{ MEMBER : participates
  ROOM ||--o{ CONVERSATION : contains
  CONVERSATION ||--o{ MESSAGE : contains
  ROOM ||--o{ ACTION : owns
  ACTION o|--o{ TASK : decomposes
  MEMBER ||--o{ SESSION : runs
  TASK ||--o{ RUN : attempts
  SESSION ||--o{ RUN : executes
  ROOM ||--o{ ARTIFACT : contains
  ARTIFACT ||--o{ ARTIFACT_REVISION : versions
  ARTIFACT_REVISION ||--o{ REVIEW : receives
  ROOM ||--o{ DECISION : contains
  DECISION ||--o{ PROPOSAL : considers
  DECISION ||--o{ BALLOT : collects
  DECISION ||--o| RECEIPT : resolves
  RECEIPT ||--o{ APPLICATION : authorizes
  ROOM ||--o{ CANDIDATE : explores
  SAMPLE_SPEC ||--o{ EVALUATION_DATASET : defines
  EVALUATION_DATASET ||--o{ SAMPLE : contains
  RUBRIC_VERSION ||--o{ CRITERION : defines
  EVALUATION_RUN ||--o{ ASSESSMENT : produces
  ROOM ||--o{ EXPERIMENT : commissions
  EXPERIMENT ||--o{ TRIAL : executes
  TRIAL ||--o{ OBSERVATION : produces
  ROOM ||--o{ EVENT : journals
```

ER diagram is a simplified projection; not all cross-reference keys are drawn.

## State transitions (initial)

- Room starts active. M1 allows direct `active → concluded` with an explicit owner reason. History stays readable and fresh writes fail. Reserve `active ↔ suspended → concluded` for later resumable workflows. Conversation: open/closed. No decision required to conclude exploratory room.
- Action: proposed → assigned → in_progress → under_review → completed; canceled/failed terminal with reason. Review optional by policy. Tasks: queued → running → succeeded/failed/canceled; retry via new run attempt, not rewriting history.
- Decision: open → frozen → resolved; frozen may return to open only by explicit invalidation/re-freeze with history; canceled terminal; unresolved outcome (tie/no quorum/insufficient evidence) does not authorize application. Keep immutable prior freeze attempts if reopened.
- Revision: immutable; acceptance is a relationship from artifact head and application record, not mutation of revision content. Old accepted head remains historical. Proposal dispositions: pending/accepted/rejected/deferred/retained; acceptance not application.
- Evaluation run: requested → running → completed/failed/canceled; individual assessment may be valid/missing/invalid. Experiment: designed → scheduled → running → analyzed/failed/canceled.

## Storage layout (example)

```
.foreseen/
  state.sqlite3
  blobs/sha256/ab/<full_sha256>
  exports/<room_id>/
    conversation.jsonl
    decisions.jsonl
    manifest.json
  analytics/          # derived Parquet when needed
```

No duplicate authoritative room JSON files. Keep credentials and generated state out of Git; configurable data directory. Backup must include DB and referenced blobs, and a restore test. File writes outside blob root are prohibited. For MVP, export only authorized room projections (exclude private sessions and raw traces).
