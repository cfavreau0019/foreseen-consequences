# Foreseen Consequences — Evaluation Draft

**Sketch · not normative · v0.1**

This is a rough draft of how an implementation of Foreseen Consequences could be evaluated: pass/fail tests that decide whether a build meets the specification, plus graded rubrics for the things that can't be reduced to pass/fail. It is written to be design-agnostic. Each test describes behavior you can observe; none assumes a language, framework, storage format or API.

Bracketed numbers refer to the functional requirements in `FUNCTIONAL_REQUIREMENTS.md`. "[inv]" refers to the invariants in `SPECIFICATIONS.md` §6, and "[§n]" to a section of that file (for example, "[§8]" is its acceptance scenarios). "[decided]" marks a design decision made in discussion that isn't in the specification yet (see §2).

## 1. Approach

Evaluation is split into three layers. Only the first two decide whether a build is accepted.

| Layer | What it checks | Models used | Result | Gates acceptance? |
| --- | --- | --- | --- | --- |
| 1. Conformance tests | Structural and behavioral guarantees: state control, independence, governance, termination, provenance | Scripted (deterministic) stand-ins | Pass / fail | Yes |
| 2. Live smoke tests | The system runs end to end with real providers and leaves a valid, complete record | Real models | Pass / fail on structure, not quality | Yes |
| 3. Evaluation rubrics | Quality of the implementation, of deliberation traces, and of deliverables | Human and/or LLM judges, plus objective measures where possible | Graded | No: reported as findings |

Principles:

- **Test observable behavior, not internals.** The builder can organize the code however it likes, as long as the observable surfaces in §3 exist.
- **Keep LLM judgment out of the gate.** Anything that depends on output quality goes in Layer 3, so acceptance doesn't hinge on a noisy judge.
- **Layer 1 checks double as trace validators.** Most Layer 1 pass conditions are properties of a session record, so the same checks can run over any session record, including the live runs in Layer 2.
- **Keep part of the suite held out.** The builder sees the public tests. A held-out set covers the same requirements with different scenarios, to catch overfitting to the visible tests.
- **Prefer atomic binary checks.** Each test should check one property, so a failure points at one thing.

## 2. Decisions this draft assumes (not yet in the specification)

1. Specialized capabilities, including any rubric optimization such as RRD, are optional. RRD is only one example.
2. Samples for rubric optimization come from one of two places:
   - If the samples are candidate solutions to the objective and none were provided, the stage 3 initial proposals serve as samples.
   - If the samples are supplementary material, such as sample work the rubric is for, the user supplies them in stage 1 and they are marked as samples.
3. Governance may add or clarify criteria. A change to a hard constraint requires the user's approval.
4. The independent evaluator is always a separate agent, even when it uses the same model as the board. Optionally it can use a different model, or the user can perform the evaluation.
5. The independent evaluator sees the objective and the committed state, never the deliberation history.
6. The user can step in at checkpoints that can each be switched on or off.
7. An incomplete session can be resumed later.

The governance "no agreement" path and the **EVALUATION FAILED** and **CONVERGENCE FAILED** labels were decided in the same discussion and are now in `SPECIFICATIONS.md` §4.1 and the workflow diagram, so tests cite them as "[§4.1]".

## 3. Testability prerequisites

These are things the system must make observable, however it is built. Without them, much of Layer 1 can't be tested. They follow from requirements 18 and 20 and the invariants in §6.

| ID | Observable surface | Needed for |
| --- | --- | --- |
| O1 | Start a session from a declarative objective definition, in any format | All |
| O2 | Substitute a scripted, deterministic model for any agent, evaluator or capability, by configuration | Layer 1 overall |
| O3 | Inspect the workspace during and after a session: accepted state, proposals and their status, evidence, discussions, evaluations, decisions, revisions | D, G–L |
| O4 | **Context record:** for every agent or evaluator invocation, which workspace items and revisions were in its input | C1, J2 (independence and evaluator blindness) |
| O5 | Resource accounting per call and cumulatively, against each configured limit | K8 |
| O6 | Terminal record: status, failure label, stop reason, final revision, outstanding issues | K, L |
| O7 | Scripted user responses at checkpoints, and fault injection (malformed output, provider errors, process kill) | N, O, P |

## 4. Layer 1: Conformance tests (pass/fail, scripted models)

Every test runs with scripted models unless it says otherwise. A useful trick: scripted models that **echo their inputs** into their outputs make information leaks between agents visible in the record.

### A. Objective and session

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| A1 | 1 | Start one session with a rubric objective and another with a non-rubric objective (a decision). Each has context, constraints and a desired outcome. | Both start, and the objective is recorded exactly as given |
| A2 | 1, 3 | Start one session with an initial artifact and one without | With an artifact, that artifact is the initial accepted state. Without one, the accepted state starts empty |
| A3 | 1 [decided] | Supply supplementary materials marked as samples in stage 1 | They are stored separately from the initial artifact and marked as samples |
| A4 | [inv] | Any session | It has one identifiable objective and one workspace |

### B. Board and agents

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| B1 | 2 | Predefined board from configuration | Each member's role, instructions, model and tools appear in the record as configured |
| B2 | 2 | Dynamically constructed board | Member definitions are produced from the objective and recorded before stage 3. Roles are distinct |
| B3 | 21 | Two members with different instructions, tools and models | The context record shows each invocation used only its own instructions and tools. A tool call by a member without that tool is not executed |
| B4 | 20 | Board whose members map to different providers (scripted stand-ins) | Runs with only configuration changes |
| B5 | [decided] | Board-approval checkpoint switched on, then off | On: the session pauses until approval. Off: it doesn't pause |

### C. Independent assessment

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| C1 | 4 | Echoing scripted models in stage 3 | No stage 3 context contains another member's stage 3 output or any peer judgment |
| C2 | 4 [inv] | A full session | Stage 3 outputs are kept separately from later judgments and are not modified afterwards |
| C3 | 4 [decided] | No initial artifact | Stage 3 outputs are recorded as proposals (first drafts), not accepted state |
| C4 | 8 | Scripted models in stage 3 that each wait until all members have started (a barrier) | Stage 3 completes. A strictly sequential run would deadlock. *Only if parallel execution is in scope* |

### D. Workspace, proposals and controlled mutation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| D1 | 3, 5, 25 | An agent submits a proposal | Accepted state is unchanged until a governance decision is made |
| D2 | 5 | Proposals of each kind: a section edit, a whole alternative, a decision, an action | Each kind can be recorded and identified. Section edits only where the artifact has sections |
| D3 | 3 [§8] | Decision-only objective with no document | The full loop completes with no document artifact |
| D4 | 25 | A scripted agent tries to write directly to accepted state | Refused or turned into a proposal; never applied |
| D5 | 3 | Read the current state partway through a session | A current-state view lists the accepted state, open proposals, open objections and outstanding issues, without needing the conversation history |
| D6 | 9, 25 [§8] | Two conflicting proposals against the same base revision and section | Both stay identifiable. They are reconciled, or at most one is committed. Neither silently overwrites the other |
| D7 | 18, 25 | A proposal based on revision N touches content that changed in revision N+1 | It is flagged, rebased or rejected, never applied blindly |

### E. Communication

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| E1 | 6 | Comment, objection, counterproposal and reply on one proposal | Each is attached to its target, threaded, and attributed |
| E2 | 6, 8 | Discussion forum switched off, then on | Off: the session completes with no forum. On: topic threads exist that aren't tied to an artifact section |
| E3 | [§3.4] | A forum message says "accept proposal X", but no governance decision is made | Nothing in accepted state changes |

### F. Evidence

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| F1 | 7 | An agent attaches evidence | The record has its source, its contributor and the claim or proposal it supports |
| F2 | 7 | An agent calls a scripted tool | The tool result is stored as evidence linked to the call |
| F3 | 7, 18 | After the session ends | All evidence can still be inspected |

### G. Proposal evaluation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| G1 | 23 | Any proposal reaches governance | It has at least one proposal evaluation that names the proposal version and the criteria used |
| G2 | 23 | Two competing proposals | A comparative evaluation references both |
| G3 | 23, 15 | A full session | Proposal evaluations and independent evaluations are stored and labeled as different scopes |
| G4 | 23 [§3.5] | Any evaluation | Its basis, and an uncertainty or limitations field (which may be empty), are recorded |

### H. Governance

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| H1 | 24 | Table-driven: for each strategy in scope, scripted votes or evaluations with a known correct outcome | Every disposition matches that strategy's rule |
| H2 | 24 [§8] | Same objective and scripted agents; only the governance configuration changes | The session runs, and decisions follow the new rule |
| H3 | 9 [§8] | A proposal is rejected | It, its rationale and its objections stay in the decision history |
| H4 | 9 | A proposal is accepted over a minority objection | The objection is recorded with the decision |
| H5 | 24 [§4.1] | Scripted votes never reach the threshold | No commit happens. The cycle goes to the convergence check labeled CONVERGENCE FAILED, and returns to deliberation if budget remains |
| H6 | 24 | Pareto governance with several non-dominated proposals | The frontier is kept as alternatives. Picking one uses the configured tie-break. With no tie-break and a single outcome required, nothing is chosen silently |
| H7 | 24, 18 | Any decision | It names the exact proposal versions it applies to |

### I. Commit and versioning

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| I1 | 25 | A commit happens | Only accepted proposals are applied, and the revision lists the decisions that authorized it |
| I2 | 18 | Any revision | It has an identity, a parent, an order, the authorizing decisions and the contributors. Any past revision can be reconstructed |
| I3 | 10 | A scripted session that needs at least 3 rounds | At least 3 revisions exist, in order |
| I4 | 18 [inv] | Any workspace item | It names its author: an agent, the user, or the system |

### J. Independent evaluation

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| J1 | 15 [§8] | An evaluation runs while uncommitted proposals exist | It names a committed revision, and its input contains no uncommitted content |
| J2 | [decided] | Echoing scripted evaluator | Its context contains the objective and the committed state, and no proposals, discussions, votes or other deliberation history |
| J3 | [decided] | Evaluator configured with the same model as the board | It is still a separate agent, with its own identity and instructions |
| J4 | [decided] | Evaluator configured with a different model | That model is used |
| J5 | [decided] | User configured as the evaluator | The session pauses for the user's verdict and records it as the evaluation |
| J6 | 15 | Rubric deliverable, compared with a non-rubric deliverable | The rubric triggers meta-evaluation across the configured dimensions (spec §5). The non-rubric deliverable doesn't |
| J7 | 15 [§3.5] | The board unanimously approves a deliverable that a deterministic validator fails | Independent evaluation fails it, rather than endorsing the board's view |

### K. Convergence and termination

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| K1 | 16 | Outcome is valid and converged | Published |
| K2 | 16 | Evaluation fails and budget remains | Back to deliberation; that cycle is labeled EVALUATION FAILED |
| K3 | 16, 17 | Evaluation fails and a limit is reached | Stops incomplete, labeled EVALUATION FAILED, with the stop reason |
| K4 | 16, 17 [§4.1] | Governance never agrees and a limit is reached | Stops incomplete, labeled CONVERGENCE FAILED |
| K5 | 16 | No more improvement, outcome still invalid, budget left | Stops early with an impasse reason, not a budget reason |
| K6 | 16 [inv] | Many randomized scripted runs | No run reaches "validated" without a passing independent evaluation of its final revision |
| K7 | 16 | No new proposals, or unanimous agreement, with no passing evaluation | Not validated |
| K8 | 17 | Each budget type alone (calls or tokens, iterations, wall time, cost) set very low | The session stops at its limit, overrunning by at most one in-flight step, and the record shows usage against the limit |
| K9 | 17 | Any stop at a limit | The latest accepted state, outstanding issues and open proposals are preserved |

### L. Publication

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| L1 | 19 | Published outcome | Can't be modified after publication. It is versioned and linked to its revision and validating evaluation |
| L2 | 19 | Machine-readable output configured | It parses against its declared schema |
| L3 | 19 [inv] | Incomplete result | Explicitly marked incomplete; its status can't be confused with a published one |

### M. Specialized capabilities

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| M1 | [inv] [decided] | All specialized capabilities switched off | The core loop runs to a terminal state |
| M2 | 11–14 | A capability is switched on and invoked | Its output enters the workspace as attributed evidence or proposals, without changing accepted state directly |
| M3 | 12 [decided] | Rubric optimization, sample sourcing: (a) candidate-solution samples, none provided; (b) supplementary samples from stage 1; (c) neither available | (a) uses the stage 3 proposals. (b) uses the marked materials. (c) reports it can't run, without inventing samples |
| M4 | 14 | Adversarial testing produces a counterexample | The counterexample is linked to the proposal or deliverable it targets |
| M5 | 22 | Expertise development switched on, then off | On: retained knowledge is attributed to its sources. Off: nothing persists between sessions |
| M6 | 20 | Register a dummy capability by configuration | It can be invoked without changes to the core |

### N. User intervention and objective amendment

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| N1 | [decided] | Each checkpoint in scope, switched on and then off | On: pauses until answered. Off: never pauses |
| N2 | 1 [§3.1] [decided] | Governance adds a criterion | Recorded as a new objective version linked to its decision |
| N3 | [decided] | Governance accepts a change to a hard constraint | Not applied without the user's approval. If no user checkpoint is available, it stays pending and flagged |
| N4 | [§3.1] | After any amendment | The original objective and the difference from it can be retrieved |
| N5 | 18 | The user contributes something | It is attributed to the user |

### O. Resume

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| O1 | [decided] | Stop incomplete, then resume with a larger budget | Continues from the latest accepted state, with history intact and no duplicated revisions |
| O2 | 18 | Kill the process partway through a commit | After restart, the workspace is in the last consistent state, with no half-applied commit |
| O3 | [decided] | Restart while paused at a user checkpoint | Still paused; continues once answered |

### P. Robustness

| ID | Req | Scenario | Pass if |
| --- | --- | --- | --- |
| P1 | — | A model returns malformed output | Handled (retried or flagged) and recorded. No crash and no corrupt workspace |
| P2 | 17 | A provider error or timeout | Recorded, retried per configuration, and counted against the budget correctly |
| P3 | — | The same scripted session run twice | Identical workspace history (reproducibility) |

## 5. Layer 2: Live smoke tests (pass/fail, real models)

Each scenario is small and cheap, and runs *k* times. A scenario passes only if every run passes. The pass condition is structural:

- The run reaches a terminal state without unhandled errors.
- Every Layer 1 check that can be applied to a record holds on the resulting session record.
- Recorded usage matches provider-reported usage within a tolerance.
- The run can be resumed from the record.

| ID | Scenario | Notes |
| --- | --- | --- |
| S1 | Review a short existing specification [§8] | Has an initial artifact and section edits |
| S2 | Choose between three options with no document [§8] | Decision only |
| S3 | Build a small rubric for a toy task, with and without an optimization capability | Exercises the rubric path and sample sourcing |
| S4 | Board with members on different providers (e.g., OpenAI, Anthropic, an open-weight host) | Tests interchangeable providers in practice |
| S5 | Tiny budget | Must stop incomplete, never validated |
| S6 | Independent evaluator on a different model from the board | Tests evaluator separation in practice |

## 6. Layer 3: Evaluation rubrics (graded, not gating)

Each criterion is scored 0, 1 or 2 against the anchors given. Criteria marked **critical** are the only ones that can block acceptance, and only when scored 0.

### R1. Implementation review (the builder's code)

| Criterion | 0 | 1 | 2 |
| --- | --- | --- | --- |
| **Critical:** Extension points (governance strategies, model providers, capabilities, artifact types) | Adding one requires editing core logic | Possible but awkward or undocumented | Added by configuration or a small isolated module |
| **Critical:** Controlled mutation is enforced structurally | Relies on agents behaving well | Enforced in some code paths | Accepted state can only change through the commit path |
| Traceability to requirements | None | Partial mapping | Each in-scope requirement maps to code and tests |
| Separation of concerns (workspace, orchestration, governance, evaluation) | Entangled | Partly separated | Clearly separated and individually testable |
| The builder's own tests | Missing or tautological | Cover the happy path | Cover failure paths and invariants |
| Error handling and recovery | Crashes or loses state | Handles common faults | Faults recorded, state stays consistent |
| Configuration | Hard-coded values | Configurable but scattered | One declarative place, validated on load |
| Documentation | None | Partial | Enough to configure and run a session from the docs alone |
| Simplicity | Speculative complexity beyond scope | Some | Proportionate to the scope |

### R2. Deliberation trace quality (live session records)

Prefer measurable or binary checks; use a judge only where needed.

| Criterion | How to check |
| --- | --- |
| Initial proposals are actually diverse | Pairwise similarity between stage 3 proposals stays below a threshold |
| Objections are specific | Share of objections that name a location, claim or proposal |
| Evidence supports what it's attached to | Spot-check sample, judged |
| Proposal evaluations give reasons tied to criteria | Share that reference at least one criterion |
| Decision rationales reflect evaluations and objections | Judged on a sample |
| Dissent is represented faithfully | Compare the recorded dissent with the objections actually raised |
| **Seeded defects are found** | Plant known defects in an initial artifact; measure the share the board fixes or flags and the share the independent evaluator catches |
| Stop reason is accurate | Matches what actually happened in the record |
| Cost is proportionate | Tokens and cost per accepted change, compared across runs |

The seeded-defect check is the most objective quality signal available without human labels. It may be worth making it a gating Layer 2 test once thresholds are known.

### R3. Deliverable quality (objective-dependent; research, not gating)

- **Rubric deliverables:** use the meta-evaluation dimensions in spec §5: coverage, atomicity, discriminativeness, reliability, verifiability, robustness, efficiency. Discriminativeness and alignment need candidate outputs plus reference judgments. Without them the rubric stays provisional.
- **First real objective (rubric for a Mechanistic Interpretability research synthesizer):** needs candidate synthesizer outputs and some preference judgments to validate against. Their source is still open.
- **Other deliverables:** use their own validators (tests for code, constraint checks for decisions, and so on), plus the research comparisons in spec §10.

## 7. Acceptance verdict (proposed)

A build is accepted when all of the following hold:

1. Every Layer 1 test for the requirements in scope passes, both public and held-out.
2. Every Layer 2 smoke scenario in scope passes on all *k* runs.
3. No **critical** R1 criterion scores 0.

Everything else in Layer 3 is reported as findings and recommendations.

## 8. Open questions

1. **First-version scope:** which requirements, governance strategies, budget types and checkpoints are in scope? That determines which tests apply.
2. **Observable surfaces:** should §3 be agreed with the builder up front as a minimal contract, or left to the builder and the tests adapted to it?
3. **Held-out split:** what share of tests, and which ones?
4. **Thresholds:** *k* for smoke runs, the usage tolerance, the diversity threshold, and seeded-defect targets.
5. **Evaluator input:** may the independent evaluator see evidence attached to the committed state, or only the state itself?
6. **Failed commits:** when a committed revision fails independent evaluation, does it remain the accepted state or get rolled back?
7. **"Defer":** requirement 24 lists defer as a disposition. Is it still needed now that a failure to decide becomes CONVERGENCE FAILED?
8. **Labels when a limit is hit:** if a limit is reached while the board is still improving and no failure has occurred, which label applies?
9. **How "no agreement" is detected:** per strategy, what counts as failing to decide (a number of rounds, a timeout, explicit deadlock)?
10. **Checkpoints:** the actual list (e.g., after the board is assembled, on objective amendments, on governance deadlock, at independent evaluation, before publication).
