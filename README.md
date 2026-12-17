# Foreseen Consequences

M1 provides a single-operator, local workspace for durable discussion and immutable text revisions. Use a trusted local directory. Anyone with machine access can select a logical principal or modify the store. There is no network service or real authentication.

## Install and verify

Python 3.11+ with SQLite, including Python 3.15. The runtime uses only the standard library. On Linux with package index access, from the checkout run

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
python examples/m1_demo.py
```

In PowerShell use `py -3.15 -m venv .venv`, then

```powershell
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python examples/m1_demo.py
```

For an offline install, use a local wheel directory containing the matching distributions for [requirements-dev.txt](requirements-dev.txt). From an activated environment, install them using `python -m pip install --no-index --find-links PATH_TO_WHEELS -r requirements-dev.txt`, then `python -m pip install --no-index --no-build-isolation .`. Tests and demo run offline in temporary directories. The demo prints its CLI transcript, including assigned IDs, and checks persisted state through the public package.

## Start a discussion

The installed `foreseen` command and `python -m foreseen.cli` call the same entry point. Use the module form where Windows blocks generated executables. Each command or query consumes one UTF-8 JSON object from stdin. The following examples use a POSIX shell.

```sh
echo '{"type":"room.create","schema_version":1,"idempotency_key":"start","payload":{"objective":"Compare designs"}}' | python -m foreseen.cli --data-dir .foreseen --actor ada execute
echo '{"type":"room.list"}' | python -m foreseen.cli --data-dir .foreseen --actor ada query
```

Pass the returned room ID to subsequent requests. The same creation request in Python returns the original result even after restart.

```python
from foreseen import ActorContext, open_host

host = open_host(".foreseen")
ada = ActorContext("ada")
room = host.execute({
    "type": "room.create", "schema_version": 1, "idempotency_key": "start",
    "payload": {"objective": "Compare designs"},
}, ada)["room_id"]
print(host.query({"type": "room.get", "room_id": room}, ada))
print(host.events(room, 0, ada))
```

## Request reference

Commands require `type`, `schema_version` 1, `idempotency_key`, an object `payload`, and `room_id` except for creation. Optional `correlation_id` is for tracing. Keys are scoped by principal and room, with a separate creation scope. Retrying with reordered JSON keys or a new correlation ID returns the original success. Reuse with a different valid operation or payload conflicts. Use a fresh key for each intended mutation.

| Operation | Payload | Authority |
|---|---|---|
| `room.create` | `objective` text, optional `context` text and `constraints`, `outcomes` arrays of strings | Local creator becomes owner |
| `room.join` | `principal_id` of new member | Owner |
| `conversation.create` | `name` | Member |
| `message.send` | `conversation_id`, `body`, optional `reply_to` message ID within that conversation | Member |
| `artifact.create` | `name`, `kind`, optional `content` | Owner |
| `artifact.propose_revision` | `artifact_id`, `base_revision_id` equal to accepted head, `content` | Member |
| `room.conclude` | `expected_version` from room.get and `reason` | Owner |

Content is an object like `{"text":"Draft","media_type":"text/plain"}`. Creation without content leaves a null head. In that case send an explicit JSON null base. A pending revision never changes the head. Decisions, application, validation, agent runs and publication are outside M1. Conclusion preserves read access and denies new writes.

Queries use `type`, optional `schema_version` 1 and `payload`, plus `room_id` except for `room.list`. Use `after` (exclusive integer, initially 0) and `limit` (1–50, default 50) inside the payload for pages.

| Query | Required payload fields | Read result |
|---|---|---|
| `room.list` | None | Memberships with room IDs and roles |
| `room.get` | None | Original objective, version, room_status, reason, members, conversations, artifacts and heads |
| `message.list` | `conversation_id` | Ordered messages, author member IDs and reply references |
| `revision.list` | `artifact_id` | Exact revision IDs, base, author, disposition, digest, size and media type |
| `revision.get` | `artifact_id`, `revision_id` | Revision metadata and verified UTF-8 text, no paging |

List queries return `items` and `next_after` (null at end). In room.get, each collection has its own continuation, e.g. `members_next_after`. Pass it as `after` and read that collection. For journal pages use `python -m foreseen.cli --data-dir .foreseen --actor ada events --room ROOM_ID --after 0`. Continue with the last visible sequence until empty. Each page contains at most 50 events. A successful mutation increments the room version once and writes one event.

Commands return `status` of `ok`, affected IDs, room version, command ID, event IDs and correlation ID. Errors return `{"status":"error","error":"..."}` with `invalid_input`, `not_found` (including out-of-scope), `unauthorized`, `conflict`, `invalid_transition` or `unavailable`. CLI exits 1 for errors. Python open and journal failures raise `HostError` with a `code`. Request limit is 1 MiB of canonical JSON, also 1 MiB on CLI stdin. IDs, names, kinds and media types are limited to 256 characters. SQLite lock timeout is two seconds.

## Backup and recovery

Stop writers and close clients, then copy the whole data directory, including `state.sqlite3`, any SQLite sidecars and `blobs/sha256`. Restore together to a fresh directory and verify heads, pending text and events. Missing or corrupted content returns `unavailable`. An interrupted write may leave unreferenced bytes. No automatic garbage collection runs. Use a local filesystem supporting atomic rename on Windows or hard links on POSIX.
