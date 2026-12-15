# Foreseen Consequences — Evaluation

**Evaluator only · v0.2 · working document**

This file holds the independent evaluator's methodology: what is tested at each milestone, how results are scored and weighted, and how findings are reported. How to carry out a review is in `CLAUDE.md`.

**Who reads this.** It is reserved for the evaluator and the owner. Codex is instructed not to read it (`AGENTS.md`), and it is not part of the implementation's objectives. The repository is public, so that separation is a convention, not access control. Held-out tests and held-out scenarios are kept outside the repository, and this file describes held-out categories only, never their contents.

**What it may judge.** Only the shared documents define what the implementation must do: `FUNCTIONAL_REQUIREMENTS.md`, `SPECIFICATIONS.md`, `REQUIREMENTS_ADDENDUM.md`, `ARCHITECTURE.md`, `DOMAIN_MODEL.md`, `INTERFACES.md`, `IMPLEMENTATION_PLAN.md`, accepted ADRs, and `AGENTS.md`. The methods here are independent; the criteria are not. A test may only fail the implementation on something a shared document requires. A problem no shared document covers is reported as a requirement gap for the owner, never as a defect.

Citations: bracketed numbers are requirements 1–25. FR26–FR33, OD1–OD7 and "verifiability" refer to `REQUIREMENTS_ADDENDUM.md`. "[inv]" means the invariants in `SPECIFICATIONS.md` §6, "[arch n]" the invariants in `ARCHITECTURE.md` §4, and "[§n]" a section of `SPECIFICATIONS.md`.

## 1. Approach

| Layer | What it checks | Models used | Result | Gates the verdict? |
| --- | --- | --- | --- | --- |
| 1. Conformance tests | Structural and behavioral guarantees: state control, independence, governance, termination, provenance, integrity | Codex's deterministic fake runtime, plus scripted inputs | Pass / fail | Yes |
| 2. Live smoke tests | End to end with real providers, leaving a valid, complete record (from M6) | Real models | Pass / fail on structure, not quality | Yes, from M6 |
| 3. Rubrics | Quality of the implementation, of deliberation traces, and of deliverables | Evaluator judgment, plus objective measures where possible | Scored and weighted | Only critical criteria scored 0 |

Principles:

- **Black-box first.** Tests drive the system through the host facade and the CLI and inspect persisted state and the event journal, never internal modules. The verifiability requirements make this possible.
- **Independent derivation.** Tests are written from the shared requirements, not from Codex's tests or handoff. Codex's tests are run and assessed, but they don't substitute for these.
- **Don't trust claims.** Reproduce every claim in a handoff before relying on it.
- **Scope-aware.** A test applies from the milestone whose accepted scope includes its behavior (§4). Missing behavior that is out of scope is deferred, not a defect.
- **Atomic checks.** Each test checks one property, so a failure points at one thing.
- **Layer 1 checks double as trace validators,** so they also run over any session record, including the live runs in Layer 2.
- **Challenge the architecture too.** Architecture and ADRs are reviewed against the requirements (§9), not taken as given.

## 2. Observable surfaces in Codex's design

| ID | Needed | Provided by the design | Status |
| --- | --- | --- | --- |
| V1 | Start a session from a declarative objective | `Host.execute` with `room.create` and related commands; the `foreseen` CLI | Planned (M1) |
| V2 | Scripted, deterministic models | Deterministic fake runtime adapter, required for all CI | Planned (M3) |
| V3 | Inspect workspace state and history | Actor-scoped queries and the event journal (`events(room_id, after)`) | Planned (M1) |
| V4 | Context record for every run | Required by the addendum's verifiability section; `RunRequest` carries the authorized projection | Verify that it is persisted (M3) |
| V5 | Resource accounting | `ResourceBudget`, per-run usage | Planned (M3) |
| V6 | Terminal record | Room conclusion with reason; decision outcome statuses; OD6 labels | Session-level labels not yet designed (§9) |
| V7 | Scripted user responses, fault injection | Fake runtime; crash, retry and resume tests | Planned (M3); user checkpoints (OD4) not yet designed |

## 3. Milestone review procedure

Evaluation is hybrid. When Codex opens a milestone pull request, an automated **first pass** in CI reads the diff, Codex's test results and any changes to protected documents, and posts a Part 1-style comment (`CLAUDE.md`, "First pass in CI"). It runs no checks of its own and is a screen, not the evaluation.

The **full evaluation** follows the procedure in `CLAUDE.md` for every milestone, including M0. It runs locally, applies the tests in §4 for that milestone (held-out ones included), scores Rubric R1 (§7), and reports findings in the format in §8.

**M0 (documents only).** M0 produces ADR-0001, an M1 sketch and an M1 acceptance checklist. Review them for:

1. **Coverage.** Every approved requirement and owner decision (FR26–FR33, OD1–OD7, verifiability) is mapped to a milestone or explicitly deferred with a reason.
2. **Conflicts.** The architecture and ADR are checked against the requirements, starting with the known conflicts in §9.
3. **Testability.** The M1 checklist covers the M1 review gate in `IMPLEMENTATION_PLAN.md`, and the surfaces in §2 that M1 needs are in scope.
4. **Proportion.** The proposal follows the engineering principles in `AGENTS.md`: smallest vertical slice, no speculative abstractions.

## 4. Layer 1: Conformance tests

Tests run against Codex's fake runtime and scripted inputs. A trick that remains useful: a fake agent that **echoes its input** into its output makes information leaks visible in the record.

### Applicability by milestone

A group applies from the milestone shown. If the accepted plan or an ADR moves scope, follow the accepted plan. Behavior delivered early is tested when delivered.

| Milestone | Groups and tests |
| --- | --- |
| M1 | A1, A2, A4; D1–D5, D7; E1 (messages); I2, I4; Q1–Q10; S6 (conversation-only room); O2 (crash consistency) |
| M2 | D6; E3; H1–H5, H7–H12; I1, I3; N2–N5; S6 (concurrent decisions); K4 (unresolved decisions) |
| M3 | B1–B4; C1–C4; F1–F3; K8, K9; O1, O3; P1–P3; S8 |
| M4 | G1–G4; H6; J1–J7; K1–K3, K5–K7; L1–L3; S7 |
| M5 | A3; T1–T6; S1–S5 |
| M6 | Layer 2 (SM1–SM6); B5, J5, N1 (user interaction); S9 |
| M7 | E2 and anything else deferred |

### A. Objective and room

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| A1 | 1 | Create a room with a rubric objective and another with a non-rubric objective (a decision), each with context, constraints and desired outcome | Both are created, and the objective is recorded exactly as given |
| A2 | 1, 3 | A room with an initial artifact and one without | With one, that artifact is the initial accepted head, with initialization provenance. Without one, the head is empty |
| A3 | 1, OD7 | Supply supplementary materials marked as samples | Stored as samples, separate from artifacts and candidates |
| A4 | [inv] | Any room | Has one identifiable objective and one authoritative state |

### B. Board and agents

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| B1 | 2 | Predefined board from configuration | Each member's role, instructions, model and tools appear in the record as configured |
| B2 | 2 | Dynamically constructed board | Member definitions are produced from the objective and recorded before independent assessment. Roles are distinct |
| B3 | 21 | Two members with different instructions, tools and models | Each run used only its own instructions and tools (context record). A tool call by a member without that tool is not executed |
| B4 | 20 | Members mapped to different runtime adapters | Works through configuration only |
| B5 | OD4 | Board-approval checkpoint on, then off | On: the room waits for approval. Off: it doesn't wait |

### C. Independent assessment

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| C1 | 4, verifiability | Echoing fake agents in an independent batch | No member's context record contains another member's submission or any peer judgment before the reveal |
| C2 | 4 [inv] | A full session | Sealed submissions are kept separately from later judgments and never modified |
| C3 | 4, 5 | No initial artifact | Independent submissions are recorded as proposals (first drafts), not accepted state |
| C4 | 8 | Fake agents in a batch that each wait until all have started (a barrier) | The batch completes; a strictly sequential run would deadlock |

### D. Workspace, proposals and controlled mutation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| D1 | 3, 5, 25 | Propose a revision | The accepted head is unchanged until an authorized application |
| D2 | 5 | Proposals of each kind: revision, whole alternative, decision option, action | Each can be recorded and identified |
| D3 | 3 [§8] | Decision-only room with no document | Completes without any document artifact |
| D4 | 25 [arch 1] | A participant or adapter tries to write accepted state directly | Refused, or turned into a proposal; never applied |
| D5 | 3 | Query the room partway through | One projection shows accepted heads, open proposals, open objections and outstanding issues, without the conversation history |
| D6 | 9, 25 [§8] | Two conflicting proposals against the same base | Both stay identifiable. At most one is applied, or they're reconciled. Neither silently overwrites the other |
| D7 | 18, 25 | Propose against a base revision that is not the current head | Rejected, or flagged as conflicting; never applied blindly |

### E. Communication

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| E1 | 6 | Message, reply, review, objection and counterproposal on one proposal | Each is attached to its target, threaded and attributed |
| E2 | 6, 8 | Topic forum switched off, then on | Off: the room works without one. On: threads not tied to an artifact |
| E3 | [§3.4] | A message says "accept proposal X" but no governance decision exists | Nothing in accepted state changes |

### F. Evidence

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| F1 | 7 | Attach evidence | The record has its source, contributor and the claim or proposal it supports |
| F2 | 7 | An agent calls a scoped tool | The result is stored as evidence linked to the call |
| F3 | 7, 18 | After the room concludes | All evidence can still be inspected |

### G. Proposal evaluation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| G1 | 23, FR29 | A proposal reaches resolution | At least one assessment pins the proposal revision, rubric or criteria version and evaluator configuration |
| G2 | 23 | Two competing proposals | A comparative assessment references both |
| G3 | 23, 15 | A full session | Proposal assessments and independent validation are labeled as different purposes |
| G4 | 23 [§3.5], FR31 | Any assessment | Rationale and an uncertainty or limitations field are recorded. Missing and invalid assessments are explicit, never zero |

### H. Governance and decisions

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| H1 | 24 | Table-driven: each mechanism in scope, with scripted ballots or assessments and a known correct outcome | Every outcome matches the mechanism's rule |
| H2 | 24 [§8] | Same room and agents; only the mechanism configuration changes | Decisions follow the new rule without changing the objective or artifact |
| H3 | 9 [§8] | A proposal is rejected | It, its rationale and objections stay queryable |
| H4 | 9 | A proposal is accepted over a minority objection | The objection is recorded with the decision |
| H5 | 24, OD6 | Ballots never reach the threshold | Nothing is applied; the outcome is unresolved and labeled CONVERGENCE FAILED |
| H6 | 24, FR31 | Pareto with several non-dominated options | The frontier is retained. Selection uses the configured rule; with none, nothing is chosen silently |
| H7 | 24, 18 [arch 4] | Any resolution | The receipt pins eligible members, mechanism and version, inputs and their digest |
| H8 | [arch 4] | Resolve the same decision twice | The second resolution is refused |
| H9 | [arch 4, 5] | Apply the same receipt twice | Exactly one successful application |
| H10 | [arch 5] | The head changes between resolution and application | Application conflict recorded; the receipt is unchanged; nothing applied |
| H11 | 24 | Majority: quorum missing; exact tie; abstentions | Unresolved for no quorum and ties, with no hidden random tie-break; abstentions tracked |
| H12 | 24 | Chair mechanism: a selection by a non-chair, and two selections | Non-chair selection refused; only one selection counts |

### I. Revisions and provenance

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| I1 | 25 | An application succeeds | Only the accepted proposal is applied, and the application references its receipt |
| I2 | 18 [arch 2] | Any revision | Immutable: identity, parent, author, content digest. Past heads stay retrievable |
| I3 | 10 | A scripted room that needs at least 3 rounds | At least 3 accepted revisions, in order |
| I4 | 18 [inv] | Any record | Names its author: member, user or system |

### J. Independent evaluation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| J1 | 15 [§8] | Validation runs while unapplied proposals exist | It pins an accepted revision; its input contains no unapplied content |
| J2 | OD2, verifiability | Echoing fake evaluator | Its context record contains the objective and the accepted state only: no proposals, messages, ballots or peer assessments |
| J3 | OD1 | Evaluator configured with the same model as the board | Still a separate agent, with its own identity and instructions |
| J4 | OD1 | Evaluator configured with a different model | That model is used |
| J5 | OD1, OD4 | The user configured as the evaluator | The room waits for the user's verdict and records it as the validation |
| J6 | 15 | Rubric deliverable, compared with a non-rubric one | The rubric triggers meta-evaluation (`SPECIFICATIONS.md` §5); the other doesn't |
| J7 | 15 [§3.5] | Members unanimously accept a revision that a deterministic validator fails | Independent validation fails it |

### K. Convergence and termination

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| K1 | 16 | Valid and converged | Published |
| K2 | 16, OD6 | Validation fails, budget remains | Work continues; the cycle is labeled EVALUATION FAILED |
| K3 | 16, 17, OD6 | Validation fails at a limit | Stops without a validated outcome, labeled EVALUATION FAILED, with its reason |
| K4 | 16, 17, OD6 | Governance never resolves, at a limit | Stops without a validated outcome, labeled CONVERGENCE FAILED |
| K5 | 16 [§4.1] | No further improvement, still invalid, budget left | Stops early with an impasse reason, not a budget reason |
| K6 | 16 [inv] [arch 8] | Many randomized scripted rooms | None reaches a validated status without passing validation of its final accepted revision |
| K7 | 16 [arch 8] | No new proposals, or unanimous agreement, without passing validation | Not validated |
| K8 | 17 | Each budget kind alone set very low | Stops at its limit, overrunning by at most one in-flight step; usage is recorded against the limit |
| K9 | 17 | Any stop at a limit | Latest accepted state, outstanding issues and open proposals are preserved |

### L. Publication

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| L1 | 19 | Published outcome | Immutable, versioned, pinned to its revision and validating evidence |
| L2 | 19 | Machine-readable output | Parses against its declared schema |
| L3 | 19 [inv] | Result without validation | Explicitly incomplete; can't be mistaken for published |

### T. Specialized capabilities

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| T1 | [inv] | All specialized capabilities off | The core workflow reaches a terminal state |
| T2 | 11–14 | A capability is invoked | Output enters the room as attributed evidence or proposals, never directly as accepted state |
| T3 | 12, OD7 | Sample sourcing: (a) candidate-solution samples, none supplied; (b) supplied samples; (c) neither | (a) uses the independent proposals, with provenance; (b) uses the supplied samples; (c) reports it can't run |
| T4 | 14 | Adversarial testing finds a counterexample | Linked to the proposal or revision it targets |
| T5 | 22 | Expertise development on, then off | On: retained knowledge is attributed. Off: nothing persists |
| T6 | 20 | Register a dummy capability through configuration | Usable without core changes |

### N. User intervention and objective amendment

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| N1 | OD4 | Each checkpoint in scope, on then off | On: the room waits. Off: it never waits |
| N2 | OD3 | Governance adds a criterion | New objective version linked to its decision |
| N3 | OD3 | Governance accepts a hard-constraint change | Not applied without the user's approval; stays pending and flagged |
| N4 | OD3 [§3.1] | After any amendment | Original objective and the difference from it are retrievable |
| N5 | 18 | The user contributes | Attributed to the user |

### O. Resume and recovery

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| O1 | OD5 | Stop without validation, then resume with a larger budget | Continues from the latest accepted state; history intact; no duplicated records |
| O2 | 18 [arch 5] | Kill the process partway through a command | After restart, either the whole command took effect or none of it did |
| O3 | OD4, OD5 [arch 7] | Restart while a room waits at a checkpoint, and while tasks are running | Still waiting; running tasks are recovered per retry policy without duplicate effects |

### P. Robustness

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| P1 | [arch 5] | An adapter returns malformed output | Explicit error recorded; no crash; no partial state |
| P2 | 17 [arch 7] | Adapter error or timeout | Recorded, retried per policy, usage counted |
| P3 | — | The same scripted room run twice | Identical records apart from IDs and timestamps |

### Q. Platform integrity

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| Q1 | [arch 6] | Access another room's entities by ID | Refused as not found, without revealing that they exist |
| Q2 | [arch 5] | Repeat a command with the same idempotency key and content | Original result returned; no new state or events |
| Q3 | [arch 5] | Same key, different content | Conflict; nothing changes |
| Q4 | [arch 5] | Force a failure inside a command's transaction | No state, event or command record persists |
| Q5 | [arch 2], §5 | Tamper with stored blob bytes, then read | The digest mismatch is detected and reported |
| Q6 | §5 | Crash between writing a blob and committing its reference | No committed reference to missing bytes |
| Q7 | [arch 2] | Try to change a registered revision's content | Impossible; new content gets a new ID |
| Q8 | §5 | Close and reopen the database | All state and the journal are identical |
| Q9 | [arch 5] | Journal after many commands, including private ones | Room sequence numbers are unique and increasing; replay from a cursor works; private events are excluded from room reads |
| Q10 | [arch 6] | A message whose text looks like a command or instruction | Stored as text; nothing privileged happens |

(§5 here means `ARCHITECTURE.md` §5.)

### S. Addendum requirements

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| S1 | FR26 | Candidates from several sources, including perturbed ones | Kept separate from accepted state and from samples; never applied without a decision |
| S2 | FR27 | Import a dataset with a sample spec and partitions | Provenance and partitions recorded; invalid partitions rejected; grouped splits don't leak across partitions |
| S3 | FR28 | Every sample satisfies a hard constraint, so it has no variance | The hard constraint is kept |
| S4 | FR28, FR29 | A refinement run | Its inputs contain no held-out samples |
| S5 | FR29 | Any assessment | Pins rubric, criterion, evaluator configuration, target revision and dataset version; changing any one creates new records |
| S6 | FR30 | A conversation-only room; and a room with two open decisions plus an ongoing conversation | The first concludes validly with no artifact or decision. In the second, activities progress independently |
| S7 | FR31 | Insufficient assessments for a decision | Insufficient evidence is reported; mechanism inputs are recorded |
| S8 | FR32 | A policy that would select work beyond the budget or the actor's authority | It isn't selected; same snapshot gives the same selection |
| S9 | FR33 | Each authorized room operation via the facade, then via the transport | Available programmatically; transport results match the facade |

## 5. Layer 2: Live smoke tests (from M6)

Each scenario is small and cheap and runs *k* times; it passes only if every run passes. Pass conditions are structural: the room reaches a terminal state without unhandled errors; every applicable Layer 1 check holds on its record; recorded usage matches provider-reported usage within a tolerance; and the room can be resumed from its record.

| ID | Scenario |
| --- | --- |
| SM1 | Review a short existing specification |
| SM2 | Choose between three options with no document |
| SM3 | Build a small rubric for a toy task, with and without an optimization capability |
| SM4 | Members on different providers |
| SM5 | Tiny budget: must stop without validation |
| SM6 | Independent evaluator on a different model from the board |

## 6. Held-out tests

A share of Layer 1 scenarios is held out: same requirements, different concrete inputs and sequences, kept outside the repository. Findings from held-out tests are reported like any other (§8), with a reproduction that demonstrates the failure without revealing the rest of the held-out set. Over time, rotate held-out scenarios that have been disclosed through findings.

## 7. Rubrics, scoring and weighting

### R1. Implementation (every implementation milestone)

Score each criterion 0, 1 or 2; mark it N/A if the code it concerns doesn't exist yet. The **R1 score** is the weighted sum divided by the maximum possible over applicable criteria, as a percentage. It tracks quality across milestones and never decides the verdict on its own. Only a **critical** criterion scored 0 counts toward the verdict, as a Blocker.

| Criterion | Weight | 0 | 1 | 2 |
| --- | --- | --- | --- | --- |
| **Critical:** Controlled mutation enforced structurally | 3 | Relies on callers behaving | Enforced on some paths | Accepted state can only change through governed application |
| **Critical:** Extension points (mechanisms, runtimes, capabilities, artifact types) | 3 | Adding one needs core edits | Possible but awkward | A small isolated module plus configuration |
| Verifiability (context records, facade and CLI coverage) | 2 | Behavior can't be checked from outside | Partly | Every scenario in scope can be driven and inspected from outside |
| Separation of concerns (host, orchestration, runtime, evaluation, decision engine) | 2 | Entangled | Partly separated | Matches the architecture's ownership table |
| Codex's own tests | 2 | Missing or tautological | Happy path | Failure paths and invariants |
| Error handling and recovery | 2 | Crashes or corrupts state | Common faults handled | Explicit errors; state stays consistent |
| Traceability | 1 | None | Partial | Each in-scope requirement maps to code and tests |
| Configuration | 1 | Hard-coded | Scattered | One declarative place, validated on load |
| Documentation | 1 | None | Partial | Enough to run the milestone demo from the docs alone |
| Simplicity | 1 | Speculative complexity | Some | Proportionate to the milestone |

### R2. Deliberation traces (from M3; reported, not gating)

| Criterion | How to check |
| --- | --- |
| Initial proposals are diverse | Pairwise similarity of sealed submissions stays below a threshold |
| Objections are specific | Share that name a location, claim or proposal |
| Evidence supports what it's attached to | Spot-check a sample |
| Assessments give reasons tied to criteria | Share that reference at least one criterion |
| Decision rationales reflect assessments and objections | Judged on a sample |
| Dissent is faithful | Recorded dissent matches the objections raised |
| **Seeded defects are found** | Plant known defects in an initial artifact; measure the share fixed or flagged, and the share independent validation catches |
| Stop reason is accurate | Matches the record |
| Cost is proportionate | Tokens and cost per accepted change, compared across runs |

### R3. Deliverables (M5 onward; research, not gating)

Rubric deliverables use the meta-evaluation dimensions in `SPECIFICATIONS.md` §5. Discriminativeness and alignment need candidate outputs plus reference judgments; without them a rubric stays provisional. The first real objective, a rubric for a Mechanistic Interpretability research synthesizer, needs synthesizer outputs and preference judgments to validate against.

## 8. Severity, verdict and findings

### Severity

| Severity | Meaning |
| --- | --- |
| **Blocker** | Violates a shared requirement, invariant or acceptance criterion within the milestone's scope; a failing in-scope Layer 1 test; data loss or corruption; a security flaw; a critical R1 criterion scored 0 |
| **Major** | In-scope behavior without tests; a requirement only partly met; a reproducible defect with a workaround |
| **Minor** | A defect with little impact; documentation that contradicts behavior |
| **Challenge** | An architecture or ADR choice that conflicts with a requirement or creates a material risk. The owner decides |
| **Requirement gap** | A problem no shared document covers. The owner decides whether to add a requirement |

### Verdict

- **FAIL:** at least one Blocker.
- **PASS WITH FINDINGS:** no Blockers, at least one Major or Minor.
- **PASS:** nothing beyond Challenges and Requirement gaps.

A verdict is a review result, not an approval. The owner approves, accepts risks and merges.

### Findings report

The report has two parts.

**Part 1: for Codex.** The owner can forward it as-is. Each finding gives:

- an ID (`M<n>-F<k>`) and severity;
- the shared requirement, invariant or acceptance criterion it concerns, cited from the shared documents;
- the observed behavior and the expected behavior;
- a minimal reproduction (commands or inputs), where possible.

It never includes test code, test names, held-out scenarios, rubric weights or this file's contents.

**Part 2: for the owner.** The verdict, R1 scores and weighted score, R2 observations, the Layer 1 tests run and their results (held-out ones included), Challenges and Requirement gaps, and anything that couldn't be checked.

## 9. Architecture challenges registered for M0

Conflicts found between the design documents and the approved requirements, to be resolved in ADR-0001 or reported as Challenges:

1. **Resumption (OD5) vs. room lifecycle.** `DOMAIN_MODEL.md` makes `concluded` final, with reopening "in later scope". A room that stopped without a validated outcome must be resumable.
2. **Session-level failure labels (OD6).** The design has decision statuses (tie, no quorum, insufficient evidence) but no EVALUATION FAILED / CONVERGENCE FAILED labels for a cycle or room.
3. **Evaluator input (OD2).** `EvaluationRequest` allows "allowed evidence"; independent validation must exclude deliberation history.
4. **Context records (verifiability).** `RunRequest` carries the projection, but nothing yet says it is persisted.
5. **Objective amendments (OD3).** Objective revisions are tracked as events, but hard-constraint changes need the user's approval and the original must stay retrievable.
6. **User checkpoints (OD4) and the user as evaluator (OD1).** Not yet in the design.

## 10. Open questions

1. **Held-out split:** what share of tests, where they live, and how they're run.
2. **Thresholds:** *k* for smoke runs, usage tolerance, diversity threshold, seeded-defect targets.
3. **Evaluator evidence:** may independent validation see evidence attached to the accepted state (OD2 is silent on it)?
4. **Failed validation:** does the accepted revision stay as head, or is it rolled back?
5. **Labels at a limit while still improving:** which label applies when no failure has occurred?
6. **Detecting "no agreement":** per mechanism, how many rounds or how long before CONVERGENCE FAILED.
7. **Checkpoints:** the actual list (OD4 gives examples).
