# Implementation progress

Status: M0 accepted with conditions on 2026-12-17. M1 authorized. No later milestone authorized.

The owner accepted ADR-0001 with Python 3.15, declared Python requirements, Linux online dev installation and dependency compatibility reporting. M1 synchronizes the domain and interface documents and provides same-conversation `reply_to`. The owner principal is the user under OD1, OD3 and OD4 until authentication exists. Propose the failure-label record in the M2 sketch and the auditor role in the M3 sketch.

M0-F1 fixed in M1 design documents. M0-F2, F3 and F6 adopted for M1. M0-F5 and F4 deferred with owner approval to the M2 and M3 sketches respectively. The earlier local repair draft is superseded by this disposition.

| Milestone | Status | Commit | Review |
|---|---|---|---|
| M0 — ratify contracts | Accepted with conditions | 0abc2d198e1260ef621afea71ab95e11a1788d5f | Owner disposition above |
| M1 — durable room | Implemented | milestone/m1-durable-room (review SHA in handoff) | Pending independent review and owner disposition |
| M2 — governed decisions | Not started | — | — |
| M3 — agent runtime | Not started | — | — |
| M4 — evaluation and inference | Not started | — | — |
| M5 — rubric lab | Not started | — | — |
| M6 — real runtime/API | Not started | — | — |
| M7 — research extensions | Deferred | — | — |

## Decision log

[ADR-0001](docs/adr/0001-incremental-host.md) defines the incremental host, local authority, storage and public contracts. The approved addendum remains in force. Owner disposition is recorded above.

## M1 handoff · 2026-12-17

Base `0c0bc94ab6f086840095f8b29806f81a4ac28388` on master. One implementer, no delegated work. M0 disposition and M1 contracts are in docs/adr/0001-incremental-host.md, ARCHITECTURE.md, DOMAIN_MODEL.md, INTERFACES.md and docs/M1.md. README.md documents both clients and installation. Added .gitignore, pyproject.toml, requirements-dev.txt, src/foreseen (public package, domain, host, CLI, storage, blobs and migration 001), tests/test_restart.py, tests/test_collaboration.py, tests/test_storage.py and examples/m1_demo.py.

| Coverage | Evidence |
|---|---|
| 1, 3, 18, OD3 foundation | Durable room with owner and objective v1, membership, scoped journal, version checks, atomic rollback, exclusive cursors, restore and retry after restart |
| 5, 25 foundation | Only owner initializes heads. Exact-base pending siblings, immutable verified text and provenance. No governance or application yet |
| 6, FR30 first slice | Separate conversations, same-conversation replies and direct exploratory closure with reason. No validation claim |
| FR33 first slice | Seven commands, five queries and journal through the public package and installed CLI. Logical principals only. No runtime or evaluator runs |

### Offline evidence

Windows, CPython 3.15.2, SQLite 3.53.4. Commands below exited 0, using the checkout as working directory unless specified. The two virtual environments and .m1-evidence logs are local only. The default sandbox temporary path exceeded the Windows build path limit. Used `$env:TEMP=$env:TMP=(Resolve-Path .venv).Path` for builds and tests.

- `python -m venv .venv`. PyPI DNS failed even with permission (install exit 1). Copied the locally installed pure Python build and test packages and metadata from Anaconda into the isolated environment, including the pytest py.py shim. Versions are pinned in requirements-dev.txt. `.\.venv\Scripts\python -m pip check` found no broken requirements. No dependency failed on Python 3.15 after setup. Pluggy 1.5.0 emitted SyntaxWarning for returns inside finally. This is observed compatibility, not an upstream support certification.
- `.\.venv\Scripts\python -m pip install --no-index --no-build-isolation -e ".[dev]"`. Initial restart test failed before package creation (exit 2), passed after installation. Initial integration suite failed (exit 1) on Windows launcher and hard-link restrictions. Windows now installs blobs by atomic rename. Tests and demo invoke the same installed CLI via the Python module.
- `.\.venv\Scripts\python -m pytest -q --tb=short` gave **13 passed** in 32.65 s. Includes two-connection race, failed migration and late command rollback, busy timeout, backup/restore of accepted and pending bytes, missing/corrupt content and scoped replies. Log in `.m1-evidence/tests.txt`.
- `.\.venv\Scripts\python examples/m1_demo.py` verified two rooms, two unchanged heads, one pending revision, eight first-room events and a closed discussion across fresh processes. Transcript in `.m1-evidence/demo.txt`.
- `.\.venv\Scripts\python -m pip wheel --no-index --no-build-isolation --no-deps . -w dist`, `python -m venv .venv-wheel`, `.\.venv-wheel\Scripts\python -m pip install --force-reinstall --no-index --find-links dist foreseen-consequences`. The initial metadata probe incorrectly indexed entry points by number (exit 1). Named lookup loaded the console entry point. From outside src, `..\.venv-wheel\Scripts\python -I ..\examples\m1_demo.py` in .venv reproduced the result with the installed migration and no development packages. Transcript in `.m1-evidence/wheel-demo.txt`.

Windows Application Control denied `foreseen.exe --help` (exit 1). Use `python -m foreseen.cli`. No local Linux/WSL or Python 3.11 run, online install or real authentication. The Linux install path is documented for CI. No live inference, agent execution, validation or publication. Next gate is independent review of the exact M1 PR head and owner disposition. M2 is unauthorized.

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
