# Implementation progress

Status: M0 proposal prepared for independent review and owner decision. No product code, implementation tests or demo exist. M1 is unauthorized.

| Milestone | Status | Commit | Review |
|---|---|---|---|
| M0 — ratify contracts | Proposed | milestone/m0-contracts (exact SHA in handoff) | Pending independent evaluation and owner approval |
| M1 — durable room | Not started | — | — |
| M2 — governed decisions | Not started | — | — |
| M3 — agent runtime | Not started | — | — |
| M4 — evaluation and inference | Not started | — | — |
| M5 — rubric lab | Not started | — | — |
| M6 — real runtime/API | Not started | — | — |
| M7 — research extensions | Deferred | — | — |

## Decision log

[ADR-0001](docs/adr/0001-incremental-host.md) proposes the incremental host, local authority, storage and public contracts. The approved addendum remains in force. Owner disposition of this ADR is pending.

## M0 handoff · 2026-12-15

- Base `f9bd6830516ac9bbb792c5bc2ba74cd001499d24` on updated local master. The initial checkout was two commits behind. The owner updated it before branching. Only root implementation instructions apply to the changed paths. No earlier ADR was present.
- Changed this ledger, [implementation plan](IMPLEMENTATION_PLAN.md), ADR-0001 and the [M1 sketch and checklist](docs/M1.md). Documentation only. One implementer, no delegated work. No evaluator materials opened or changed.
- Coverage is planning only. Original 1–25 and FR26–FR33 retain their roadmap mapping. ADR-0001 maps OD1–OD7 and both verifiability obligations. M1 targets partial 1, 3, 5, 6, 18, FR30 and FR33 with authority checks supporting 25 and original objective retrieval supporting OD3.
- Inspection commands `git status --short --branch`, `git rev-parse HEAD`, `git ls-files`, `py -0p`, `git --version` and `python -m pip --version` succeeded (0). Git warned about an inaccessible unrelated directory. Untracked environment and IDE files were left alone. Initial branch creation was blocked by Git write permissions. `git switch -c milestone/m0-contracts` succeeded with permission (0).
- Local Windows tools are Git 2.54.0.windows.1, CPython 3.15.2, SQLite 3.53.4 and pip 26.2.2. Isolated Python import discovery found venv but neither setuptools nor pytest. The combined command lookup returned 1 with no uv found. No packages installed. Dependency compatibility, pinned build/test inputs and wheel availability must be checked in M1.
- Documentation checks used isolated Python to resolve relative links, compare command names with the interface document and check OD rows and checklist counts. Initial command matching failed (1) because PowerShell consumed Markdown backticks. Escaping them in the check fixed it (0). No application checks were run. Proposed offline commands and expected demo evidence are in the M1 checklist.
- Next gate is independent review of the exact M0 commit, then owner resolution of findings, ADR approval and explicit M1 authorization. No push, merge or automatic review requested.

## Milestone handoff template

- ID / date / base SHA / head SHA / branch:
- Approved scope / requirements:
- Actual changed files and contracts:
- Acceptance tests and demo evidence:
- Commands, exit status, failures and unrun checks:
- Decisions/ADRs, limitations, unresolved risks:
- Claude evaluation: reviewed SHA / verdict / finding IDs and their dispositions (fixed, disputed, deferred with owner approval):
- Owner disposition / next authorized milestone:
