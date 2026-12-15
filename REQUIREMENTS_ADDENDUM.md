# Foreseen Consequences — requirements addendum

Status: proposed implementation baseline, subject to owner review. Extends SPECIFICATION.md v0.2 (requirements 1–25, Page revision 88). The original file and workflow drawing are preserved as historical inputs. This addendum takes precedence for the implementation plan only when its proposals are approved; do not silently rewrite the canonical Page.

## Changes in interpretation

- A **Room** is the persistent collaboration boundary; an agent **Session** is its private execution context. A room can survive sessions and workflow runs. A board is a team of members in a room, not a separate mandatory runtime.
- A room may have multiple artifacts, conversations, actions and decisions, with independent lifecycles. Conversation-only and creative rooms need not have a deliverable or formal vote. The original propose/evaluate/decide/commit/validate loop is a *workflow pattern*, not a global phase machine. Independent initial assessments remain available and required by workflows that declare them.
- The workspace is a logical, authoritative view of room state, not necessarily a directory or a single document. It includes pending work and evidence, while explicitly distinguishing accepted artifact heads and binding decisions from proposals.
- Evaluation, statistical inference, mechanism, governance and control policy are separate. A mechanism computes an outcome from frozen inputs; governance authorizes it; a policy chooses what activity to initiate next. Not all decisions need statistics or ballots. Experiments may be commissioned to reduce uncertainty.
- Candidates are alternatives to the immediate objective; evaluation samples are content that an evaluator judges. For a rubric-building room, candidate rubrics are not the target content dataset. Sample acquisition may need independent generators, retrieval, simulation, actual task execution, or controlled perturbations. A supplied dataset is sufficient for an initial implementation.
- Agent runtimes and transports are replaceable boundaries. A real agent can be local, SDK-backed, or externally hosted. Use established protocol terminology, not proprietary themed terms, for technical interfaces. GRP-inspired is not a claim of wire compatibility.

## Proposed additional requirements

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

FR26–29 refine earlier conversation proposals; FR30–33 are proposed consolidations of subsequent design discussion, not already approved canonical requirements. See IMPLEMENTATION_PLAN.md for milestone coverage and deferred scope.

## Non-goals for the first usable release

Full GRP conformance; distributed agents or multi-tenant deployment; advanced UI; real-time collaborative text editing; arbitrary shell/code execution; complete RRD reproduction; trained RL policy; comprehensive voting catalog; automatic persistent expertise acquisition. These are deferred, not declared impossible or incompatible.
