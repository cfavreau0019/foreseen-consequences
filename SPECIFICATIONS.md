# Foreseen Consequences

**Functional and conceptual specification · v0.2 · Working draft**

*Make the unforeseen foreseeable.*

Foreseen Consequences is a general-purpose multi-agent deliberation and evaluation framework. A board of independently configured agents collaborates through a shared workspace to construct, challenge, evaluate, and refine solutions under an explicit governance protocol.

This specification defines what the system should do, not how it must be implemented. It expands the current functional requirements and workflow into a common reference for future architecture and implementation proposals.

## 1. Purpose and scope

The system addresses complex objectives for which a satisfactory result is not necessarily obvious at the outset. It should support both constructing a solution and determining the standards by which that solution should be evaluated.

Representative objectives include:

| Objective | Possible outcome | Evaluation approach |
| --- | --- | --- |
| Rubric design | Evaluation criteria and scoring guidance | Coverage, discriminativeness, reliability, robustness |
| Architecture design | Design specification or architectural decision | Correctness, feasibility, maintainability, complexity |
| Research planning | Hypothesis, methodology, or experimental protocol | Scientific validity, relevance, feasibility, reproducibility |
| Software development | Code, implementation proposal, or review findings | Tests, benchmarks, specification alignment |
| Data and schema design | Dataset specification or data model | Semantic consistency, coverage, data quality |
| General decision-making | Selected alternative, recommendation, or unresolved trade-off | Evidence, constraints, consequences, competing objectives |

Rubric generation is a specialized application of the framework, not its defining purpose. The result of a session need not be an editable document; it may instead be code, structured data, a decision, a set of alternatives, or another objective-appropriate outcome.

The system is not intended to guarantee correctness simply by increasing the number of agents or reaching agreement. Evaluation should be grounded in the objective, available evidence, and suitable validation methods.

## 2. Central design principles

- **Workspace-centered deliberation:** The shared workspace, rather than the conversation, is the primary state of multi-agent deliberation. Artifacts and discussions are complementary, not mandatory communication mechanisms.
- **Agent individuality:** Each board member is an individual agent with distinct instructions, expertise, responsibilities, and context. An expert persona alone is not a substitute for relevant knowledge or tools.
- **Independence before interaction:** Preserve initial independent assessments before exposing agents to peer judgments, where applicable, to reduce anchoring and conformity.
- **Evidence-grounded evaluation:** Prefer verifiable evidence, formal constraints, source material, and empirical tests where available. LLM judgment is one evaluation method, not the sole source of truth.
- **Explicit governance:** Proposing, evaluating, authorizing, and committing a change are distinct functions. The authority to modify the accepted state must be defined.
- **Preservation of dissent:** Disagreement and unresolved alternatives are legitimate outcomes; consensus must not be manufactured merely to terminate deliberation.
- **Bounded refinement:** Continue only while meaningful improvement is possible within the session's resource constraints.
- **Implementation neutrality:** Support interchangeable models, tools, strategies, and artifact types without requiring a particular agent framework, database, or editor.

## 3. Conceptual components

### 3.1 Objective (experiment protocol)

The objective establishes the purpose of the session and the conditions under which an outcome can be considered satisfactory. It may include:

- The problem, question, or task to be addressed.
- Relevant context, reference materials, and any initial artifacts.
- Explicit requirements, hard constraints, and desired outcomes.
- Available evaluation criteria or instructions for developing them.
- Resource limits and, where specified, a preferred governance or deliberation strategy.

The objective is the reference against which proposals and final outcomes are judged. Refinements to an objective must not silently override the user's original intent or constraints; any authorized change should be identifiable in the session history.

### 3.2 Board and individual agents

A board is a collection of agents selected or constructed for a particular objective. Each member should have an identifiable role, individual instructions or prompt, domain expertise, responsibilities, context, and available capabilities.

Board composition may use predefined agents, dynamically generated agents, or a combination. A dedicated persona/agent recommender could infer suitable expertise and produce candidate agent definitions, but this is an optional implementation rather than a required service.

Agents may work independently or concurrently, and may interact through the workspace or discussion channels. They need not use the same model or identical tools. The system should permit meaningful diversity of knowledge, evidence, and perspectives, rather than relying on persona variation alone.

Expertise development is an optional extension: an agent may research an unfamiliar topic, retrieve relevant knowledge, and retain useful findings. Evidence gathered for a session should be attributable to its sources. How persistent agent knowledge is stored, updated, or verified remains an implementation decision.

### 3.3 Shared workspace (test chamber)

The workspace is the central, persistent state of a deliberation session. It accommodates document-centered collaboration without making documents obligatory.

| Workspace element | Purpose |
| --- | --- |
| Objective and constraints | Reference intent and boundaries of the session |
| Authoritative state | Currently accepted artifacts, decisions, and outcomes |
| Artifacts | Documents, code, data, rubrics, specifications, or other relevant objects |
| Proposals | Pending edits, alternative solutions, decisions, or suggested actions |
| Evidence | References, observations, calculations, research findings, and test results |
| Discussions and annotations | Comments, objections, replies, and optional topic-oriented forums |
| Evaluations | Initial assessments, proposal-level judgments, and deliverable-level validation |
| Decision history | Accepted, rejected, deferred, and retained alternatives; rationale and dissent |
| Revision and session state | Versions, progress, outstanding issues, and resource usage |

The authoritative state must be distinguishable from pending proposals. Agents can contribute proposals, comments, and evidence without automatically changing accepted artifacts or decisions. Accepted state changes are governed by the decision protocol.

The workspace should make it possible to understand the current state of a problem without reconstructing the entire history of conversational exchanges. Revision history remains available for traceability and review.

### 3.4 Communication and collaboration

The framework should support complementary forms of communication:

- Independent assessments before peer exposure.
- Section-level or artifact-level edit proposals, where the artifact supports them.
- Inline annotations, critiques, counterproposals, and responses.
- Topic-oriented discussion forums for issues that do not map naturally to a particular artifact section.
- Structured proposals and decisions for changes to shared state.

Direct discussion is optional. An agent may participate entirely through proposals, annotations, evidence, and evaluations. Discussion should inform deliberation but should not independently confer authority to change accepted state.

### 3.5 Evaluation capabilities

Evaluation operates at two levels:

| Level | Evaluand | Purpose |
| --- | --- | --- |
| Proposal evaluation | Individual or competing proposed changes, solutions, or actions | Inform governance before adoption |
| Independent overall evaluation | The current outcome or committed deliverable | Establish quality, validity, completeness, and remaining deficiencies |

These are logically separate responsibilities even if an implementation reuses underlying evaluation tools. The overall evaluator should not simply endorse the board's decision; it must independently assess the result using objective-appropriate methods.

Evaluation methods may include absolute or pairwise LLM judgments, rubric-conditioned scoring, panels of independent judges, deterministic validators, empirical tests, formal analysis, and adversarial counterexamples. No single method is required for every objective. Existing requirements and evaluation standards should be used when available; otherwise the board may help discover and articulate suitable criteria.

Agreement between evaluators is not sufficient evidence of validity. Evaluations should preserve the basis of a judgment, uncertainty, relevant limitations, and unresolved concerns when applicable.

### 3.6 Governance (control protocol)

Governance determines which proposals can become part of the authoritative workspace. It consumes proposals, assessments, evidence, constraints, and relevant discussion, then produces explicit decisions.

| Strategy | Decision mechanism |
| --- | --- |
| Chair / leadership | A designated decision-maker authorizes changes |
| Majority | Decisions follow a defined voting threshold |
| Weighted voting | Votes are weighted according to specified roles or responsibilities |
| Consensus | Adoption requires the configured level of agreement |
| Evaluation-based | Selection is driven by proposal evaluations and decision rules |
| Pareto-based | Retain non-dominated alternatives across multiple quality dimensions |
| Hybrid | Combine strategies or use escalation rules for exceptional cases |

These are candidate strategies, not a requirement to implement every one in the first release. No default has been selected.

For Pareto-based governance, retaining the frontier and selecting a single alternative are distinct operations. If the objective requires a single outcome, an additional preference, constraint, or tie-breaking rule may be necessary.

A decision may accept, reject, defer, or retain a proposal as an alternative. Conflicts between proposals must be reconciled before incompatible changes are committed. The decision record should preserve the reason for the disposition and any material objections.

### 3.7 Specialized capabilities

Optional capabilities should be available when they are relevant to the objective, rather than forced into every deliberation cycle:

- Evidence retrieval and domain research.
- Criterion discovery, decomposition, and optimization.
- Adversarial testing and counterexample generation.
- Domain-specific evaluators and executable tests.
- Statistical assessment of reliability, redundancy, or discrimination.

Agents and evaluators may use these capabilities to investigate specific problems and contribute their findings to the workspace. The framework does not prescribe the implementation of any specialized capability.

## 4. Proposed workflow

The functional workflow is represented in `foreseen_consequences_workflow.drawio`. Bracketed references below correspond to the functional requirements in Section 7. Each numbered stage in the diagram carries the same stage number and requirement references as its row in this table; stage 10's two outcome boxes divide that row's requirements between them.

| Stage | Functional behavior | Requirements |
| --- | --- | --- |
| 1. Define objective | Establish intent, context, constraints, and desired outcome | 1 |
| 2. Assemble board | Select or construct individual agents and configure their capabilities | 2, 20–22 |
| 3. Independent assessment | Collect initial judgments and proposals before peer exposure | 4, 8 |
| 4. Expert deliberation | Use the shared workspace to formulate, critique, and refine proposals; invoke specialized capabilities as needed | 3, 5–8, 11–14, 18, 20, 22 |
| 5. Evaluate proposals | Assess alternatives against objectives, criteria, and evidence | 23 |
| 6. Govern and reconcile | Determine the disposition of proposals and preserve disagreements | 9, 24 |
| 7. Commit authorized changes | Update the authoritative workspace using accepted changes | 10, 18, 25 |
| 8. Independent evaluation | Evaluate the committed outcome; perform meta-evaluation when the outcome is an evaluator or rubric | 15 |
| 9. Check convergence and budget | Determine validity, remaining opportunities for improvement, and available resources | 16, 17 |
| 10. Freeze and publish, or stop | Publish the validated outcome or retain the incomplete state and stopping rationale | 16–19 |

Initial proposals can populate the workspace without being treated as accepted decisions. If there is a pre-existing artifact, that artifact may constitute the initial accepted state.

The core refinement loop is **propose → evaluate → decide → update → independently evaluate → repeat**.

```mermaid
flowchart TD
    A[Define objective] --> B[Assemble board]
    B --> C[Independent assessment]
    C -->|Initial proposals| W[(Shared workspace)]
    W -->|Read current state| D[Expert deliberation]
    D -.->|As needed| T[Specialized capabilities]
    T -.->|Evidence and findings| W
    D --> E[Evaluate proposals]
    E -.->|As needed| T
    E --> F[Govern and reconcile]
    F --> G[Commit authorized changes]
    F -->|No agreement| I
    G -->|Update accepted state| W
    G -->|Committed snapshot| H[Independent evaluation]
    H -.->|As needed| T
    H --> I{Converged and valid?}
    R[Session resource limits] -.-> I
    I -->|Yes| J[Freeze and publish]
    I -->|No, not converged and resources remain| D
    I -->|No, limit reached or impasse| K[Retain incomplete result]
```

This is a conceptual control flow, not a requirement for a synchronous or strictly sequential runtime. Parallel work, local discussion, and evidence gathering can occur within a cycle. Governance and validation must nevertheless refer to an identifiable state or proposal version.

### 4.1 Convergence and termination

Convergence and validity are distinct. Convergence concerns the likelihood of further meaningful improvement; validity concerns whether the outcome satisfies the relevant standards and constraints.

A session can end with a validated deliverable, or with an explicitly incomplete result when resource limits or an unresolved impasse prevent satisfactory completion. An absence of new proposals, repeated agreement, or budget exhaustion must not by itself be treated as successful validation.

The convergence check therefore has three outcomes:

| Condition | Outcome |
| --- | --- |
| Converged and valid | Freeze and publish |
| Not converged, and resources remain | Continue deliberation |
| A stopping limit is reached, or the session has converged without a valid outcome (impasse) | Stop and retain an incomplete result |

An impasse can end a session before its resources are exhausted.

A cycle can fail in two distinguishable ways, and each is labeled accordingly:

- **EVALUATION FAILED:** the committed outcome did not pass independent evaluation.
- **CONVERGENCE FAILED:** governance could not reach a decision under its configured rules. Nothing is committed, and the cycle goes directly from governance to the convergence check.

In both cases, deliberation continues if resources remain; otherwise the session stops with an incomplete result that carries the label. The label names are provisional.

The outcome should retain its revision, relevant evaluations, outstanding objections or unresolved issues, and the reason for completion or termination. Specific thresholds and stopping heuristics remain configurable design decisions.

## 5. Rubric generation as a specialization

A rubric is one type of deliverable that Foreseen Consequences may construct, validate, and refine. The same board, workspace, governance, and overall evaluation mechanisms apply.

The rubric workflow may combine deductive criterion generation from the objective, contrastive discovery using candidate solutions, recursive decomposition, expert critique, adversarial testing, and empirical validation. RRD-inspired operations should be composable rather than hard-wired into the framework.

Representative rubric operations include generating criteria, finding missing requirements, decomposing broad criteria, identifying redundant or misaligned criteria, estimating discriminativeness, and assigning or optimizing weights. The precise algorithm, statistical estimators, and sampling methods have not been selected.

Mandatory constraints should remain distinct from scored quality dimensions: a safety or correctness requirement is not expendable simply because all sampled candidates satisfy it. Diagnostic criteria may also be useful for explaining failures or providing optimization feedback.

Meta-evaluation of a rubric may examine:

| Dimension | Question |
| --- | --- |
| Coverage and alignment | Are the important objectives and requirements represented? |
| Atomicity and non-redundancy | Are distinct properties assessed without unnecessary double-counting? |
| Discriminativeness | Can the rubric distinguish meaningfully better and worse candidates? |
| Reliability | Do evaluators interpret and apply it consistently? |
| Verifiability and traceability | Is each criterion grounded in requirements or evidence and assessable in practice? |
| Robustness and generalization | Does the rubric resist gaming and hold up on unseen candidates? |
| Efficiency | Is its evaluation cost proportionate to the value it provides? |

Where suitable candidates, reference judgments, or objective tests exist, they should be used to evaluate these properties. Where such evidence is missing, a model-generated rubric remains provisional rather than independently established human preference.

A published rubric may be consumed by external evaluation or optimization systems, such as a GEPA-based workflow. Freezing the rubric version for each optimization run avoids silently changing the quality standard during candidate comparison. This is a proposed integration pattern, not a required dependency.

## 6. Traceability and functional invariants

The following statements clarify how the functional requirements are intended to work together. They are conceptual invariants for design review, not an implementation schema:

- Each session has an identifiable objective and shared workspace.
- Contributions are attributable to the responsible agent and, where relevant, the artifact or proposal version being considered.
- Initial independent assessments can be retained separately from judgments formed after deliberation.
- Proposals and accepted state are distinguishable; authoritative changes require an applicable governance decision.
- Proposal evaluation and overall outcome evaluation have distinguishable scopes and results.
- Evidence, decisions, revisions, and unresolved dissent remain inspectable after a session concludes.
- Specialized capabilities and direct discussions are optional; the core workflow can run without a document or a rubric.
- A session cannot be represented as successfully validated solely because its resource budget has been exhausted.

## 7. Functional requirements (canonical numbering)

The following 25 requirements reproduce `FUNCTIONAL_REQUIREMENTS.md`. The numbering is retained for compatibility with the workflow diagram and subsequent design documents. Approved requirements FR26–FR33 and owner decisions OD1–OD7 are in `REQUIREMENTS_ADDENDUM.md`.

1. **Objective definition:** Accept rubric or non-rubric objectives, context, constraints, and desired outcomes or deliverables.
2. **Board composition:** Select predefined agents or dynamically construct a board appropriate to the objective, with distinct expertise, perspectives, and responsibilities.
3. **Shared workspace:** Maintain authoritative, mutable shared state containing artifacts (documents, code, data, decisions), proposals, evidence, discussions, evaluations, and decision history. A document is optional.
4. **Independent assessment:** Allow experts to formulate initial judgments without influence from other members.
5. **Collaborative editing and proposals:** Allow agents to propose section-level edits, alternative solutions, decisions, or actions without directly overriding authoritative state.
6. **Communication modalities:** Support inline comments, objections, counterproposals, responses, and optional discussion forums for direct agent-to-agent exchanges.
7. **Evidence gathering:** Allow agents to consult source documents, research, external tools, and empirical results to substantiate proposals and judgments.
8. **Parallel participation:** Enable agents to work concurrently, with direct conversation optional rather than required.
9. **Conflict resolution:** Reconcile competing proposals and preserve meaningful disagreements, rejected alternatives, and unresolved issues.
10. **Iterative refinement:** Repeatedly propose, evaluate, decide, and update shared state across multiple rounds.
11. **Criterion discovery:** When relevant, identify missing, implicit, or insufficiently articulated evaluation criteria or requirements.
12. **Criterion decomposition:** When constructing or refining rubrics, break broad criteria into atomic, measurable components (RRD-inspired).
13. **Criterion optimization:** When relevant, assess criterion redundancy, discrimination, alignment, and weighting.
14. **Adversarial testing:** Generate counterexamples or stress tests that expose weaknesses in proposed solutions or deliverables.
15. **Independent evaluation:** Assess the overall deliverable using objective-appropriate criteria, evidence, and tests; perform meta-evaluation when the deliverable is an evaluator or rubric.
16. **Convergence detection:** Determine when further deliberation is unlikely to yield meaningful improvements; distinguish validated completion from an unresolved stop.
17. **Resource constraints:** Support configurable inference, iteration, time, and cost budgets; preserve the current state and outstanding issues when limits are reached.
18. **Versioning and provenance:** Preserve workspace revisions, contributions, evidence, evaluations, decisions, and rationale.
19. **Artifact publication:** Produce a finalized, versioned, human- and/or machine-readable outcome or deliverable when validated; otherwise retain an explicitly incomplete result.
20. **Extensibility:** Support interchangeable agent configurations, models, tools, artifact types, communication, evaluation, governance, and deliberation strategies.
21. **Agent individuality:** Each member operates as an individual agent with distinct instructions, responsibilities, context, knowledge, and tools.
22. **Expertise development:** Optionally enable agents to acquire, refine, and retain relevant knowledge through research and retrieval.
23. **Proposal evaluation:** Assess individual or competing proposals against relevant objectives, criteria, and evidence before adoption; distinguish this from overall deliverable evaluation.
24. **Configurable governance:** Determine authority for accepting, rejecting, deferring, or retaining proposals through interchangeable strategies (e.g., chair, majority, weighted voting, consensus, evaluation-based selection, or Pareto-based selection with a tie-breaking rule where needed).
25. **Controlled state mutation:** Commit only authorized changes to authoritative shared state; preserve alternatives, dissent, and the decision rationale.

## 8. Illustrative acceptance scenarios

These are proposed functional acceptance scenarios derived from the requirements. They do not prescribe implementation or constitute a comprehensive test suite.

| Scenario | Expected observable behavior |
| --- | --- |
| Review an existing specification | Agents independently identify issues, attach comments and proposed edits, and a governance decision determines which edits enter the accepted revision. |
| Deliberate without a document | Agents compare competing choices in the workspace, assess evidence and trade-offs, and record a governed decision or retained alternatives. |
| Construct a rubric | The board discovers and refines criteria, optionally applies RRD-inspired methods, and an independent evaluator assesses rubric quality. |
| Conflicting concurrent edits | Incompatible proposals remain identifiable and are reconciled or deferred; neither silently overwrites the accepted state. |
| Change governance strategy | The same deliberation model can support a chair-based or voting-based decision protocol without redefining the objective or artifact. |
| Preserve dissent | A rejected proposal and its rationale or objection remain visible in the decision history. |
| Evaluate a committed outcome | Independent assessment refers to the identifiable accepted revision rather than an unapproved candidate. |
| Budget exhaustion | The session stops, preserving its latest accepted state and outstanding issues without claiming successful validation. |

## 9. Unresolved design decisions

The following questions should be addressed by subsequent architecture proposals, not settled prematurely in this specification.

- **Runtime and orchestration:** Execution model, scheduling, parallelism, event-driven versus round-based participation, and when agents receive updated context.
- **Workspace representation:** File-based, database-backed, or hybrid state; artifact addressing, edit representation, revision tracking, concurrency handling, and recovery.
- **Agent configuration:** Prompt schema, model selection, role selection, dynamic persona recommendation, and expertise acquisition or persistence.
- **Governance:** Initial supported strategy, voting thresholds, authority and permissions, deadlock handling, conflicts of interest, Pareto selection, and user intervention.
- **Evaluation:** Selection or generation of criteria, judge independence, calibration, evidence requirements, scoring scales, statistical aggregation, and RRD implementation details.
- **Convergence and resources:** Improvement thresholds, invalid-result handling, budget enforcement, and stopping rules, including whether a valid outcome that has not yet converged may be published when a stopping limit is reached.
- **User interface:** Whether to provide a live editor, forum, experiment monitoring interface, or an initial command-line/API experience.
- **Integration:** How to expose evaluators and results to external research harnesses, GEPA, repositories, or other systems.

An initial prototype may implement a limited subset of optional capabilities and strategies, but its limitations should be explicit. A separate implementation plan should identify the actual MVP scope and the evidence needed to validate it.

## 10. Research direction

A possible research question is whether workspace-centered multi-agent deliberation improves the quality, reliability, and efficiency of evaluation criteria and other complex deliverables relative to conversation-centered methods.

An experimental comparison could include a single-agent baseline, single-agent iterative reflection, independent expert assessments with synthesis, conversational multi-agent debate, and workspace-centered deliberation with and without adversarial testing. Comparisons should control for inference budget where possible and use independent or external validation of outcomes.

Relevant measurements depend on the objective and may include downstream judgment accuracy, expert alignment, reliability, criterion redundancy, robustness, generalization, deliverable quality, and cost. The superiority of workspace-centered deliberation is a hypothesis, not a premise of the specification.

## 11. Companion artifacts and terminology

- `FUNCTIONAL_REQUIREMENTS.md`: canonical functional requirements 1–25.
- `REQUIREMENTS_ADDENDUM.md`: approved requirements FR26–FR33, owner decisions OD1–OD7 and verifiability requirements.
- `foreseen_consequences_workflow.drawio`: editable functional workflow diagram corresponding to the 25 numbered requirements.
- `SPECIFICATIONS.md`: this elaboration of the objectives, components, workflow, and functional requirements.

The project name is **Foreseen Consequences**, with the proposed repository name `foreseen-consequences` and Python package name `foreseen`. The optional industrial research-laboratory aesthetic is a presentation layer: board members may be called research personnel, a workspace a test chamber, and a governance strategy a control protocol. Technical terminology should remain descriptive and unambiguous in the architecture and codebase. No theme is required for system functionality.

This file and the companion diagram are snapshots of the current requirements. Future changes should be reconciled across all three artifacts; no automatic synchronization mechanism is currently specified.
