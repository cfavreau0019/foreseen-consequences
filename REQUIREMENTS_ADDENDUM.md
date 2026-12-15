# Foreseen Consequences — requirements addendum

Status: **approved by the owner on 2026-12-15.** This covers requirements FR26–FR33 and owner decisions OD1–OD7 below. The addendum extends `SPECIFICATIONS.md` v0.2 and requirements 1–25 in `FUNCTIONAL_REQUIREMENTS.md`, and the repository is the source of truth for all of them. For implementation, this addendum and accepted ADRs take precedence where they conflict with `SPECIFICATIONS.md`. The original requirement numbers remain traceable.

## Changes in interpretation

These interpretations are the basis for FR26–FR33 and for `ARCHITECTURE.md`.

- A **Room** is the persistent collaboration boundary; an agent **Session** is its private execution context. A room can survive sessions and workflow runs. A board is a team of members in a room, not a separate mandatory runtime.
- A room may have multiple artifacts, conversations, actions and decisions, with independent lifecycles. Conversation-only and creative rooms need not have a deliverable or formal vote. The original propose/evaluate/decide/commit/validate loop is a *workflow pattern*, not a global phase machine. Independent initial assessments remain available and required by workflows that declare them.
- The workspace is a logical, authoritative view of room state, not necessarily a directory or a single document. It includes pending work and evidence, while explicitly distinguishing accepted artifact heads and binding decisions from proposals.
- Evaluation, statistical inference, mechanism, governance and control policy are separate. A mechanism computes an outcome from frozen inputs; governance authorizes it; a policy chooses what activity to initiate next. Not all decisions need statistics or ballots. Experiments may be commissioned to reduce uncertainty.
- Candidates are alternatives to the immediate objective; evaluation samples are content that an evaluator judges. For a rubric-building room, candidate rubrics are not the target content dataset. Sample acquisition may need independent generators, retrieval, simulation, actual task execution, or controlled perturbations. A supplied dataset is sufficient for an initial implementation.
- Agent runtimes and transports are replaceable boundaries. A real agent can be local, SDK-backed, or externally hosted. Use established protocol terminology, not proprietary themed terms, for technical interfaces. GRP-inspired is not a claim of wire compatibility.

## Additional requirements (approved)

| ID | Requirement | Acceptance intent |
|---|---|---|
| FR26 | Candidate populations | Retain independently proposed alternatives and historical/perturbed candidates, separate from accepted state and evaluation samples. |
| FR27 | Sample specification and acquisition | Define target task, sampling scope, provenance and partitions; import or acquire target content by configurable methods. Support candidate generation separately. |
| FR28 | Empirical evaluator refinement | Use target-content assessments to discover/decompose/filter/refine criteria; compare alternative evaluators via meta-evaluation. Never eliminate hard constraints merely for lack of variance. |
| FR29 | Evaluation version control | Pin rubric, criterion, evaluator configuration, candidate revision and sample dataset version; preserve observations and distinguish development/calibration from held-out validation. |
| FR30 | Independent concurrent activities | Permit conversations, work, experiments, evaluations and decisions to coexist in one room; a conversation-only room is valid. |
| FR31 | Quantitative decision support | Retain criterion-level observations, support uncertainty-aware analysis and explicit mechanism inputs; report when evidence is insufficient. |
| FR32 | Configurable control policy | Select eligible activities subject to state, authority, dependencies and budget. Adaptive learning is an optional research extension, not a first-release obligation. |
| FR33 | Interoperability boundary | Separate participant messages, internal commands/events and client transport; use replaceable runtime and storage interfaces, and expose authorized room operations programmatically. |

FR26–FR29 refine earlier conversation proposals; FR30–FR33 consolidate subsequent design discussion. See `IMPLEMENTATION_PLAN.md` for milestone coverage and deferred scope.

## Owner decisions (approved)

These decisions were made in design discussion with the owner. They are requirements on the implementation, with the same standing as FR26–FR33.

| ID | Decision |
|---|---|
| OD1 | **Independent evaluator identity.** Independent overall evaluation (requirement 15) is performed by an agent separate from every board member, even when it uses the same model. Configuration can assign it a different model, or assign the evaluation to the user. |
| OD2 | **Independent evaluator input.** The independent evaluator receives the objective and the committed state it is evaluating. It does not receive deliberation history: proposals, discussions, ballots or peer assessments. |
| OD3 | **Objective amendments.** Governance may add or clarify criteria. Each amendment creates a new objective version linked to the decision that authorized it, and the original objective remains retrievable. A change to a hard constraint takes effect only with the user's approval; until then it stays pending and flagged. |
| OD4 | **User checkpoints.** The user can intervene at checkpoints that can each be switched on or off, for example board approval, objective amendment, governance deadlock, independent evaluation and publication. At an enabled checkpoint the room waits for the user's response. |
| OD5 | **Resumption.** A room that stopped without a validated outcome, because of a limit, an impasse or a failure, can be resumed later, for example with a larger budget. It continues from its latest accepted state with its history intact. The room lifecycle must allow this, for example by suspending rather than concluding, or by authorized reopening. |
| OD6 | **Failure labels.** Failed cycles carry the labels defined in `SPECIFICATIONS.md` §4.1. EVALUATION FAILED means the committed outcome failed independent evaluation. CONVERGENCE FAILED means governance reached no decision, which includes a tie, no quorum or insufficient evidence. |
| OD7 | **Sample sourcing.** If the samples are candidate solutions to the objective and none were supplied, the independent initial proposals may serve as samples, with provenance pointing to the proposals they came from. If the samples are supplementary material, the user supplies them with the objective, marked as samples. If neither is available, any capability that needs samples reports that it cannot run rather than inventing samples. |

## Verifiability

The independent evaluator verifies the implementation from the outside, so the implementation must support it:

- Every agent or evaluator run records the projection of room state it was given, or a digest plus references sufficient to reconstruct it. This is what makes independence (requirement 4) and evaluator input (OD2) checkable after the fact.
- The host facade and the CLI are sufficient to drive any supported scenario and to inspect its results, without importing internal modules.

## Non-goals for the first usable release

Full GRP conformance; distributed agents or multi-tenant deployment; advanced UI; real-time collaborative text editing; arbitrary shell/code execution; complete RRD reproduction; trained RL policy; comprehensive voting catalog; automatic persistent expertise acquisition. These are deferred, not declared impossible or incompatible.
