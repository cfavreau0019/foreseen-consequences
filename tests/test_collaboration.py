import json
import subprocess
import sys

import pytest

from foreseen import ActorContext, HostError, open_host


class Client:
    def __init__(self, root, cli):
        self.root = root
        self.cli = cli
        self.host = open_host(root)
        self.index = 0

    def call(self, op, room=None, actor="alice", *, key=None, error=None, **payload):
        self.index += 1
        data = dict(type=op, payload=payload, schema_version=1)
        if room:
            data["room_id"] = room
        method = "query" if op.endswith((".get", ".list")) else "execute"
        if method == "execute":
            data["idempotency_key"] = key or str(self.index)
        if self.cli:
            result = launch(self.root, actor, method, data=data)
        else:
            result = getattr(self.host, method)(data, ActorContext(actor))
        assert result.get("error") == error, result
        assert result["status"] == ("error" if error else "ok")
        return result


def launch(root, actor, *args, data=None, raw=None):
    command = [sys.executable, "-m", "foreseen.cli",
               "--data-dir", str(root), "--actor", actor, *args]
    process = subprocess.run(command, cwd=root, capture_output=True, timeout=20,
                             input=raw if raw is not None else json.dumps(data).encode())
    assert not process.stderr, process.stderr
    result = json.loads(process.stdout)
    assert process.returncode == int(result["status"] == "error")
    return result


@pytest.fixture(params=["facade", "cli"])
def client(request, tmp_path):
    return Client(tmp_path, request.param == "cli")


def test_discussion(client):
    call = client.call
    objective = dict(objective="Discuss", constraints=["Keep transcript"],
                     outcomes=["notes"], context="文")
    made = call("room.create", key="initial", **objective)
    room = made["room_id"]
    assert call("room.create", key="initial", **objective) == made
    call("room.create", key="initial", objective="other", error="conflict")
    call("room.join", room, "eve", principal_id="eve", error="not_found")
    bob = call("room.join", room, principal_id="bob")
    call("room.join", room, "bob", principal_id="eve", error="unauthorized")
    call("room.join", room, principal_id="bob", error="conflict")
    first, second = [call("conversation.create", room, name=x)["conversation_id"] for x in "ab"]
    parent = call("message.send", room, conversation_id=first, body="room.conclude")
    reply = dict(body="réponse", reply_to=parent["message_id"])
    call("message.send", room, "bob", conversation_id=second, error="not_found", **reply)
    call("message.send", room, conversation_id=first, reply_to="absent", body="x", error="not_found")
    posted = call("message.send", room, "bob", key="post", conversation_id=first, **reply)
    state = call("room.get", room, "bob", limit=1)
    assert state["version"] == 6 and state["objective_version"] == 1
    assert all(state[k] == v for k, v in objective.items())
    assert not state["artifacts"]
    assert call("room.get", room, after=state["conversations_next_after"])["conversations"][0]["conversation_id"] == second
    call("room.conclude", room, "bob", expected_version=6, reason="end", error="unauthorized")
    call("room.conclude", room, expected_version=5, reason="end", error="conflict")
    closed = call("room.conclude", room, expected_version=6, reason="done")
    assert closed["version"] == 7
    call("message.send", room, conversation_id=first, body="late", error="invalid_transition")
    assert call("message.send", room, "bob", key="post", conversation_id=first, **reply) == posted
    state = call("room.get", room)
    assert (state["status"], state["reason"]) == ("ok", "done")
    assert state["room_status"] == "concluded"
    page = call("message.list", room, conversation_id=first, limit=1)
    assert page["items"][0]["reply_to"] is None
    item, = call("message.list", room, conversation_id=first, after=page["next_after"])["items"]
    assert item["reply_to"] == parent["message_id"] and item["member_id"] == bob["member_id"]
    assert not call("message.list", room, conversation_id=second)["items"]
    events = open_host(client.root).events(room, 2, ActorContext("alice"))
    assert [e["sequence"] for e in events] == list(range(3, 8))
    assert events[0]["type"] == "conversation.created"
    assert events[-2]["actor_id"] == "bob" and events[-2]["causation_id"] == posted["command_id"]
    assert events[-2]["correlation_id"] == posted["correlation_id"]
    assert events[-2]["event_id"] == posted["event_ids"][0]
    assert events == launch(client.root, "bob", "events", "--room", room, "--after", "2")["events"]
    assert not client.host.events(room, 7, ActorContext("bob"))


def test_artifacts_and_scope(client):
    call = client.call
    a, b = [call("room.create", objective=x)["room_id"] for x in "ab"]
    call("room.join", a, principal_id="bob")
    assert not call("room.list", actor="eve")["items"]
    assert len(call("room.list", actor="bob")["items"]) == 1
    call("room.get", a, "eve", error="not_found")
    first = call("conversation.create", a, key="shared", name="one")["conversation_id"]
    second = call("conversation.create", b, key="shared", name="two")["conversation_id"]
    msg = call("message.send", a, "bob", key="shared", conversation_id=first, body="x")
    call("message.send", b, conversation_id=second, reply_to=msg["message_id"], body="y", error="not_found")
    call("message.list", b, conversation_id=first, error="not_found")
    content = dict(text="A\r\nλ", media_type="text/plain")
    initial = dict(name="../x", kind="doc", content=content)
    call("artifact.create", a, "bob", error="unauthorized", **initial)
    x, y = [call("artifact.create", a, **initial) for _ in range(2)]
    other = call("artifact.create", b, **initial)
    assert x["revision_id"] != y["revision_id"]
    target = dict(artifact_id=x["artifact_id"])
    base = x["revision_id"]
    update = dict(**target, base_revision_id=base, content=dict(content, media_type="text/html"))
    call("artifact.propose_revision", b, error="not_found", **update)
    call("artifact.propose_revision", a, "eve", key="proposal", error="not_found", **update)
    pending = call("artifact.propose_revision", a, "bob", key="proposal", **update)
    call("artifact.propose_revision", a, "bob", **update)
    for bad in [None, "missing", other["revision_id"], y["revision_id"], pending["revision_id"]]:
        call("artifact.propose_revision", a, error="conflict", **dict(update, base_revision_id=bad))
    call("artifact.propose_revision", a, error="invalid_input", content=content, **target)
    for field in ("proposal_id", "decision_id", "accepted_revision_id"):
        call("artifact.propose_revision", a, error="invalid_input", **update, **{field: "x"})
    revisions = call("revision.list", a, **target)["items"]
    assert [r["disposition"] for r in revisions] == ["accepted", "pending", "pending"]
    assert revisions[0]["digest"] == revisions[1]["digest"]
    assert revisions[0]["media_type"] != revisions[1]["media_type"]
    assert revisions[0]["member_id"] != revisions[1]["member_id"]
    assert revisions[0]["size"] == len(content["text"].encode())
    heads = call("room.get", a)["artifacts"]
    assert [h["accepted_revision_id"] for h in heads] == [base, y["revision_id"]]
    read = dict(target, revision_id=pending["revision_id"])
    assert call("revision.get", a, **read)["text"] == content["text"]
    call("revision.get", a, "eve", error="not_found", **read)
    call("revision.get", b, error="not_found", **read)
    call("revision.get", a, error="not_found", **dict(read, artifact_id=y["artifact_id"]))
    empty = call("artifact.create", a, name="empty", kind="doc")
    assert empty["accepted_revision_id"] is None
    call("artifact.propose_revision", a, artifact_id=empty["artifact_id"],
         base_revision_id=None, content=content)
    assert call("room.get", a)["artifacts"][-1]["accepted_revision_id"] is None
    for op in ["decision.create", "decision.apply", "artifact.set_head"]:
        call(op, a, error="invalid_input")
    with pytest.raises(HostError, match="not_found"):
        client.host.events(a, 0, ActorContext("eve"))
    assert launch(client.root, "eve", "events", "--room", a)["error"] == "not_found"


def test_malformed_and_bounds(tmp_path):
    host = open_host(tmp_path)
    actor = ActorContext("alice")
    command = dict(type="room.create", schema_version=1, idempotency_key="k", payload={"objective": "x"})
    for bad in [dict(actor="bob"), dict(role="owner"), dict(schema_version=True),
                dict(payload={"objective": "x", "role": "owner"}), dict(payload=None),
                dict(payload={"objective": "x" * 1048576})]:
        assert host.execute(dict(command, **bad), actor)["error"] == "invalid_input"
    for raw in [b'{}', b'{"a":1,"a":2}', b'\xff', b'x' * 1048577]:
        assert launch(tmp_path, "alice", "execute", raw=raw)["error"] == "invalid_input"
    for limit in (0, 51, True):
        assert host.query(dict(type="room.list", payload=dict(limit=limit)), actor)["error"] == "invalid_input"
    with pytest.raises(HostError, match="invalid_input"):
        host.events("room", -1, actor)
    assert not host.query(dict(type="room.list"), actor)["items"]
