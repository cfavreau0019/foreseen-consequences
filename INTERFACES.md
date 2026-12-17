# Interfaces and execution contracts

Proposed FC contracts, not GRP endpoints or claims of protocol compatibility. Implement only the portions scheduled in IMPLEMENTATION_PLAN.md. Prefer typed Python interfaces and pure domain functions; validate untrusted JSON at boundaries. Type names and examples below are normative for the proposed design, but concrete signatures may be revised via ADR before implementation.

## 1. Three message planes

| Plane | Payload | Authority |
|---|---|---|
| Participant | Message, review, proposal, assessment | content attributed to member; text alone never executes privileged action |
| Internal | Command, committed Event, Task, RunResult | typed, validated; only host commits authoritative changes |
| External | CLI/Python, HTTP request, SSE, future MCP/A2A | authenticated actor mapped to room permissions; transport delegates to host |

## 2. Command / query application facade

```python
class Host(Protocol):
    def execute(self, command: Command, actor: ActorContext) -> CommandResult: ...
    def query(self, query: Query, actor: ActorContext) -> QueryResult: ...
    def events(self, room_id: str, after: int, actor: ActorContext) -> Iterable[Event]: ...
```

M1 example command (actor is derived from authenticated/local context, not trusted from JSON):

```json
{
  "type": "artifact.propose_revision",
  "schema_version": 1,
  "room_id": "room_1",
  "idempotency_key": "cmd_008",
  "correlation_id": "action_2",
  "payload": {
    "artifact_id": "art_1",
    "base_revision_id": "rev_1",
    "content": {"media_type": "text/markdown", "text": "Revised specification"}
  }
}
```

In M1, `artifact.propose_revision` requires an explicit base matching the current head (null only for a headless artifact). The command and event omit `decision_id` and `proposal_id`. Reject both fields on M1 input. In M2, `proposal.submit` binds the immutable revision to a decision. Only the owner may initialize a head during creation.

M1 `message.send` accepts a conversation ID, body and optional `reply_to`. Validate the existing visible parent within that room and conversation before insertion. For missing, hidden or out-of-scope targets return `not_found` without mutation. Return the parent reference in `message.list` and `message.sent` (null for an unthreaded message).

Result includes command ID, entity IDs, new versions, event IDs, status and typed error if applicable. Same key + same canonical request digest returns existing result without new state/events; same key with changed request returns conflict. Successful command state and event append atomic. Validation failure changes no authoritative state. Permission checks also apply to replayed results and event streaming. A mutation may include expected entity version/head. Standard errors: invalid_input, unauthorized, not_found (scope-safe), conflict, invalid_transition, budget_exhausted, unresolved, unavailable. HTTP maps to appropriate 4xx/5xx; domain codes independent of transport.

Core commands by milestone: `room.create`, `room.join`, `room.conclude`, `conversation.create`, `message.send`, `artifact.create`, `artifact.propose_revision`, `review.submit`, `decision.create`, `proposal.submit`, `ballot.submit`, `decision.freeze`, `decision.resolve`, `decision.apply`, then action/task/batch/evaluation/experiment operations. Queries use actor-scoped projections, not raw SQL or runtime histories.

See the [M1 request and result reference](README.md) for public types, errors and bounds. The human owner principal is the user for OD1, OD3 and OD4 until authentication exists.

## 3. Event journal and scheduler

```json
{
  "event_id": "evt_42",
  "room_id": "room_1",
  "sequence": 42,
  "type": "artifact.revision.proposed",
  "schema_version": 1,
  "actor_id": "principal_3",
  "correlation_id": "action_2",
  "causation_id": "cmd_008",
  "occurred_at": "2026-12-15T16:00:00Z",
  "visibility": "room",
  "payload": {"artifact_id": "art_1", "revision_id": "rev_2", "base_revision_id": "rev_1"}
}
```

Initial event vocabulary: room.created, member.joined, conversation.created, message.sent, artifact.created, artifact.revision.proposed, review.submitted, decision.created, proposal.submitted, ballot.submitted, decision.frozen, decision.resolved, decision.unresolved, artifact.head.advanced, application.conflicted, action.created, task.queued, run.started, run.completed, run.failed, independent_batch.revealed, assessment.recorded, experiment.completed, budget.exhausted, room.concluded. Add events with versioned schemas as needed. Private events are never included in general SSE. Payloads prefer references over large bodies. No reliance on delivery order across rooms.

In-process event dispatcher reads committed journal; scheduling transaction creates task with unique dedupe key `(policy_version,event_id,activity_key)`. On restart, process from durable cursor; advance cursor only with durable schedule records. Queue claims transactional; stale running tasks recovered to queued or failed by explicit retry policy. Set finite max attempts, cancellation and timeouts. Never launch follow-up solely from agent text. Policy should select eligible activities; initial policy is deterministic and bounded.

## 4. Agent runtime adapter

```python
class AgentRuntime(Protocol):
    async def run(self, request: RunRequest) -> RunResult: ...
```

RunRequest: run_id, task_id, agent definition/version, room/member/session IDs, instructions, authorized workspace projection or snapshot, allowed tool descriptors, expected output schema, budget allocation, timeout, seed if supported. RunResult: typed contributions, output references, tool call metadata, usage, status/error, runtime session reference. Contributions can propose message/review/assessment/action/etc.; host validates before applying. Adapters may issue allowed host commands via a scoped capability client, not access DB. Private session context separate from room state. Read-only tools or deterministic local test tools first. No raw arbitrary shell as a default tool. One fake deterministic adapter for all CI; later one real SDK/provider adapter with opt-in integration test and environment-held credentials. Do not assume SDKs expose equivalent group-chat facilities.

## 5. Evaluation, samples, mechanisms and policies

```python
class Evaluator(Protocol):
    async def evaluate(self, request: EvaluationRequest) -> list[Assessment]: ...

class SampleAcquirer(Protocol):
    async def acquire(self, spec: SampleSpec, budget: BudgetGrant) -> DatasetManifest: ...

class Mechanism(Protocol):
    def resolve(self, inputs: FrozenDecisionInput) -> MechanismResult: ...

class ControlPolicy(Protocol):
    def select(self, snapshot: RoomProjection, eligible: list[Activity]) -> list[Activity]: ...
```

EvaluationRequest pins target revision/content hash, rubric/criterion version, evaluator version, purpose, dataset version/partition (if relevant), replicate ID and allowed evidence. Return score/verdict or invalid/missing, scale, rationale/evidence, config and usage refs. Proposal evaluation and overall validation are different purposes; meta-evaluation evaluates rubric quality using content judgments. Deterministic validators can return hard pass/fail; missing is never silently treated as fail or zero. Import supplied samples first; distinct candidate generation and content acquisition adapters later. Validate partitions and provenance.

Mechanism inputs frozen eligible voters, option IDs, ballots, assessment/inference refs, constraints, mechanism configuration/version and seed if applicable. MechanismResult selects zero/one/multiple options, gives status (selected, retained_set, tie, insufficient_evidence, no_quorum, invalid), explanation and diagnostics. No side effects. Governance checks authority and transition, writes receipt; separate apply command uses receipt + exact expected head. Majority MVP: eligible set frozen; explicit quorum count, strict >50% of valid cast ballots, tie/no quorum unresolved; abstentions tracked, no hidden random tie break. Chair MVP: exactly one authorized chair selection, eligible proposal. Scoring and Pareto later: explicit direction, normalization, missing policy, hard gates and ties; preserve full vector and input matrix. No arbitrary default weighting or confidence threshold.

ControlPolicy never bypasses budgets or permission. Start with manual commands then event-triggered bounded rules. Adaptive policies deferred until reward, evaluation and comparison baselines exist.

## 6. Proposed REST API (later milestone; no need to build before local flow)

| Verb | Path | Service operation |
|---|---|---|
| POST | /v1/rooms | create |
| GET | /v1/rooms/{room_id} | scoped projection |
| POST | /v1/rooms/{room_id}/members | join/assign |
| GET/POST | /v1/rooms/{room_id}/conversations | list/create |
| GET/POST | /v1/conversations/{id}/messages | list/send |
| GET/POST | /v1/rooms/{room_id}/artifacts | list/create |
| GET/POST | /v1/artifacts/{id}/revisions | list/propose with base |
| POST | /v1/revisions/{id}/reviews | review |
| GET/POST | /v1/rooms/{room_id}/decisions | list/create |
| POST | /v1/decisions/{id}/proposals | propose |
| POST | /v1/decisions/{id}/ballots | vote |
| POST | /v1/decisions/{id}/freeze | freeze inputs |
| POST | /v1/decisions/{id}/resolve | resolve |
| GET | /v1/decisions/{id}/receipt | inspect |
| POST | /v1/decisions/{id}/apply | apply authorized change |
| GET/POST | /v1/rooms/{room_id}/actions | list/create |
| GET | /v1/runs/{id} | status |
| GET/POST | /v1/rooms/{room_id}/evaluations | list/request |
| GET/POST | /v1/rooms/{room_id}/experiments | list/commission |
| GET | /v1/rooms/{room_id}/events?after=42 | replay |
| GET | /v1/rooms/{room_id}/events/stream | SSE (Last-Event-ID cursor) |

All writes require an idempotency key, appropriate auth context and expected version where relevant. All entity ID lookups scope through room membership. Paginate lists, bounded body sizes, explicit response models. SSE replays from cursor, then live polling or notification; reconnect safe, duplicate delivery allowed. For MVP local-only, bind loopback, explicit local actor credentials before exposing endpoints; no internet-facing deployment. MCP tools can wrap application commands later; A2A may delegate tasks to remote agent services. Do not build both until a use case requires them.
