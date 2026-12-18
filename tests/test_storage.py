import hashlib
import shutil
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

import pytest

from foreseen import ActorContext, HostError, open_host
from foreseen import blobs, storage

OWNER = ActorContext("owner")


def command(op, key, room=None, **payload):
    data = dict(type=op, payload=payload, schema_version=1, idempotency_key=key)
    if room:
        data["room_id"] = room
    return data


@pytest.fixture
def store(tmp_path):
    root = tmp_path / "store"
    host = open_host(root)
    room = host.execute(command("room.create", "k", objective="Research"), OWNER)["room_id"]
    return root, host, room


def create(room):
    return command("artifact.create", "k", room, name="../../escape", kind="notes",
                   content=dict(text="seed", media_type="text/plain"))


def read(host, room, art, rev):
    return host.query(dict(type="revision.get", room_id=room,
                           payload=dict(artifact_id=art, revision_id=rev)), OWNER)


def test_migration_rollback_and_version(tmp_path, monkeypatch):
    original = Path.read_text

    def broken(path, *args, **kwargs):
        sql = original(path, *args, **kwargs)
        return sql + "\nINVALID SQL;" if path.name == "001.sql" else sql

    with monkeypatch.context() as m:
        m.setattr(Path, "read_text", broken)
        with pytest.raises(HostError, match="unavailable"):
            open_host(tmp_path)
    with storage.connection(tmp_path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 0
        assert not db.execute("SELECT name FROM sqlite_master").fetchall()
    open_host(tmp_path)
    open_host(tmp_path)
    with storage.connection(tmp_path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 1
        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert db.execute("PRAGMA busy_timeout").fetchone()[0] == 2000
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        db.execute("PRAGMA user_version=2")
    with pytest.raises(HostError, match="unavailable"):
        open_host(tmp_path)


def test_single_effect_and_digest(store):
    root, host, room = store
    barrier = threading.Barrier(2)
    req = create(room)

    def race(i):
        other = open_host(root)
        barrier.wait(timeout=10)
        return other.execute(dict(req, correlation_id=str(i)), OWNER)

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(race, range(2))
    assert a == b and a["version"] == 2
    req["payload"] = dict(reversed(req["payload"].items()))
    assert open_host(root).execute(req, OWNER) == a
    assert host.execute(command("conversation.create", "k", room, name="new"), OWNER)["error"] == "conflict"
    req["payload"]["content"]["text"] = "changed"
    assert host.execute(req, OWNER)["error"] == "conflict"
    assert len(host.events(room, 0, OWNER)) == 2
    assert len(list(root.rglob("?" * 64))) == 1


def test_failed_after_install_before_record(store):
    root, host, room = store
    with storage.connection(root) as db:
        db.execute("""CREATE TRIGGER late_failure BEFORE INSERT ON command_record
                      BEGIN SELECT RAISE(ABORT,'injected'); END""")
    assert host.execute(create(room), OWNER)["error"] == "unavailable"
    assert len(list(root.rglob("?" * 64))) == 1
    host = open_host(root)
    assert len(host.events(room, 0, OWNER)) == 1
    state = host.query(dict(type="room.get", room_id=room), OWNER)
    assert state["version"] == 1 and not state["artifacts"]
    with storage.connection(root) as db:
        assert db.execute("SELECT count(*) FROM blob").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM command_record").fetchone()[0] == 1
        db.execute("DROP TRIGGER late_failure")
    assert host.execute(create(room), OWNER)["version"] == 2


def test_stage_failure(store, monkeypatch):
    root, host, room = store

    def fail(_):
        raise OSError("flush failed")

    monkeypatch.setattr(blobs.os, "fsync", fail)
    assert host.execute(create(room), OWNER)["error"] == "unavailable"
    assert not any(p.is_file() for p in (root / "blobs").rglob("*"))
    assert len(host.events(room, 0, OWNER)) == 1


def test_restore_integrity_confinement_and_missing(store, tmp_path):
    root, host, room = store
    initial = host.execute(create(room), OWNER)
    art, rev = initial["artifact_id"], initial["revision_id"]
    second = host.execute(command("artifact.propose_revision", "next", room,
                                  artifact_id=art, base_revision_id=rev,
                                  content=dict(text="next", media_type="text/plain")), OWNER)
    restored = open_host(shutil.copytree(root, tmp_path / "restored"))
    assert read(restored, room, art, rev)["text"] == "seed"
    assert read(restored, room, art, second["revision_id"])["text"] == "next"
    digest = hashlib.sha256(b"seed").hexdigest()
    path = root / "blobs" / "sha256" / digest[:2] / digest
    assert path.read_bytes() == b"seed" and not (tmp_path / "escape").exists()
    with pytest.raises(HostError, match="unavailable"):
        blobs.location(root, "../" + "x" * 61)
    path.write_bytes(b"evil")
    assert read(host, room, art, rev)["error"] == "unavailable"
    assert host.execute(dict(create(room), idempotency_key="again"), OWNER)["error"] == "unavailable"
    path.unlink()
    assert read(host, room, art, rev)["error"] == "unavailable"
    assert len(host.events(room, 0, OWNER)) == 3


def test_replay_requires_current_membership(store):
    root, host, room = store
    host.execute(command("room.join", "add", room, principal_id="member"), OWNER)
    req = command("conversation.create", "c", room, name="chat")
    actor = ActorContext("member")
    assert host.execute(req, actor)["status"] == "ok"
    # Simulate loss of access without introducing an M1 revocation command.
    with storage.connection(root) as db:
        db.execute("DELETE FROM member WHERE principal_id='member'")
    assert host.execute(req, actor)["error"] == "not_found"
    assert host.query(dict(type="room.get", room_id=room), actor)["error"] == "not_found"


def test_lock_timeout_and_paged_history(store):
    root, host, room = store
    with closing(sqlite3.connect(root / "state.sqlite3")) as other:
        other.execute("BEGIN IMMEDIATE")
        req = command("conversation.create", "talk", room, name="chat")
        assert host.execute(req, OWNER)["error"] == "unavailable"
    conversation = host.execute(req, OWNER)["conversation_id"]
    for i in range(51):
        host.execute(command("message.send", str(i), room, conversation_id=conversation, body=str(i)), OWNER)
    events = host.events(room, 0, OWNER)
    assert len(events) == 50
    assert [e["sequence"] for e in host.events(room, events[-1]["sequence"], OWNER)] == [51, 52, 53]
