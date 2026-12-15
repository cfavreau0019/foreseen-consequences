**Working draft**

*Make the unforeseen foreseeable.* An independent multi-agent deliberation and evaluation research framework.

**Central design principle:** The shared workspace, rather than the conversation, is the primary state of multi-agent deliberation. Artifacts and discussions are complementary, not mandatory communication mechanisms.

## Functional requirements

1) **Objective definition:** Accept rubric or non-rubric objectives, context, constraints, and desired outcomes or deliverables.

2) **Board composition:** Select predefined agents or dynamically construct a board appropriate to the objective, with distinct expertise, perspectives, and responsibilities.

3) **Shared workspace:** Maintain authoritative, mutable shared state containing artifacts (documents, code, data, decisions), proposals, evidence, discussions, evaluations, and decision history. A document is optional.

4) **Independent assessment:** Allow experts to formulate initial judgments without influence from other members.

5) **Collaborative editing and proposals:** Allow agents to propose section-level edits, alternative solutions, decisions, or actions without directly overriding authoritative state.

6) **Communication modalities:** Support inline comments, objections, counterproposals, responses, and optional discussion forums for direct agent-to-agent exchanges.

7) **Evidence gathering:** Allow agents to consult source documents, research, external tools, and empirical results to substantiate proposals and judgments.

8) **Parallel participation:** Enable agents to work concurrently, with direct conversation optional rather than required.

9) **Conflict resolution:** Reconcile competing proposals and preserve meaningful disagreements, rejected alternatives, and unresolved issues.

10) **Iterative refinement:** Repeatedly propose, evaluate, decide, and update shared state across multiple rounds.

11) **Criterion discovery:** When relevant, identify missing, implicit, or insufficiently articulated evaluation criteria or requirements.

12) **Criterion decomposition:** When constructing or refining rubrics, break broad criteria into atomic, measurable components (RRD-inspired).

13) **Criterion optimization:** When relevant, assess criterion redundancy, discrimination, alignment, and weighting.

14) **Adversarial testing:** Generate counterexamples or stress tests that expose weaknesses in proposed solutions or deliverables.

15) **Independent evaluation:** Assess the overall deliverable using objective-appropriate criteria, evidence, and tests; perform meta-evaluation when the deliverable is an evaluator or rubric.

16) **Convergence detection:** Determine when further deliberation is unlikely to yield meaningful improvements; distinguish validated completion from an unresolved stop.

17) **Resource constraints:** Support configurable inference, iteration, time, and cost budgets; preserve the current state and outstanding issues when limits are reached.

18) **Versioning and provenance:** Preserve workspace revisions, contributions, evidence, evaluations, decisions, and rationale.

19) **Artifact publication:** Produce a finalized, versioned, human- and/or machine-readable outcome or deliverable when validated; otherwise retain an explicitly incomplete result.

20) **Extensibility:** Support interchangeable agent configurations, models, tools, artifact types, communication, evaluation, governance, and deliberation strategies.

21) **Agent individuality:** Each member operates as an individual agent with distinct instructions, responsibilities, context, knowledge, and tools.

22) **Expertise development:** Optionally enable agents to acquire, refine, and retain relevant knowledge through research and retrieval.

23) **Proposal evaluation:** Assess individual or competing proposals against relevant objectives, criteria, and evidence before adoption; distinguish this from overall deliverable evaluation.

24) **Configurable governance:** Determine authority for accepting, rejecting, deferring, or retaining proposals through interchangeable strategies (e.g., chair, majority, weighted voting, consensus, evaluation-based selection, or Pareto-based selection with a tie-breaking rule where needed).

25) **Controlled state mutation:** Commit only authorized changes to authoritative shared state; preserve alternatives, dissent, and the decision rationale.

Approved requirements FR26–FR33 and owner decisions OD1–OD7 are in `REQUIREMENTS_ADDENDUM.md`.

