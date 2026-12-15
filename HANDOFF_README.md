# Foreseen Consequences — implementation handoff

Copy these documents into the repository root (and diagram into docs/) after inspecting existing files. Do not overwrite existing AGENTS.md, CLAUDE.md, or SPECIFICATION.md without reconciling differences. No source code, repo access, or agent execution is part of this pack.

Read order: SPECIFICATION.md (preserved v0.2), REQUIREMENTS_ADDENDUM.md (proposed newer changes), ARCHITECTURE.md (logical design + Mermaid diagrams), DOMAIN_MODEL.md (entity/schema map + ER diagram), INTERFACES.md (API/event/runtime/mechanism contracts), IMPLEMENTATION_PLAN.md (staged roadmap and requirement traceability), EVALUATION.md (independent review rubric). AGENTS.md and CLAUDE.md are role-specific instructions; PROGRESS.md is the working ledger; RELATED_WORK.md is the attribution starting point. docs/foreseen_consequences_workflow_v2.drawio is the original workflow pattern, not the mandatory state-driven architecture. Mermaid diagrams are in Markdown, editable as text; no new draw.io file is included.

Start with Codex prompt:
> Read AGENTS.md and the handoff documents. Perform M0 only: inspect the existing repository and reconcile the proposed architecture with the actual files; identify blocking contract decisions, record proposed ADR-0001, and prepare a short M1 implementation sketch and acceptance checklist. Do not implement M1 until I approve.

After approving M0:
> Implement M1 only according to AGENTS.md, the accepted architecture/ADR and IMPLEMENTATION_PLAN.md. Use the smallest sufficient vertical slice. Run the full offline acceptance suite and demo. Return the exact commit SHA and milestone handoff; stop before M2.

Claude review prompt (fill in SHA values):
> Independently review M1 from base <BASE_SHA> to head <HEAD_SHA> using CLAUDE.md and EVALUATION.md. Inspect the code and tests, derive your own checks, run them in a separate worktree or disposable checkout, and return an evidence-backed review report. Do not edit source or tests. Distinguish deferred scope from defects. Do not approve the next milestone.

Then authorize Codex to repair specific findings, have Claude review the new SHA, approve/merge yourself, and repeat for subsequent milestones. Separate review from implementation context where possible.
