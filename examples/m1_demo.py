"""Use the installed CLI in fresh processes, then verify with the public facade."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from foreseen import ActorContext, open_host


def demo(root: Path) -> None:
    def invoke(actor, operation, request=None, *args):
        proc = subprocess.run(
            [sys.executable, "-m", "foreseen.cli", "--actor", actor,
             "--data-dir", str(root), operation, *args],
            input=json.dumps(request).encode(), capture_output=True, cwd=root, timeout=20)
        result = json.loads(proc.stdout)
        print(actor, operation, request or args, "=>", json.dumps(result))
        if proc.returncode or result["status"] != "ok":
            raise RuntimeError(result)
        return result

    def send(op, key, room=None, actor="ada", **payload):
        data = dict(type=op, schema_version=1, idempotency_key=key, payload=payload)
        if room:
            data["room_id"] = room
        return invoke(actor, "execute", data)

    def discuss(room):
        send("room.join", "join", room, principal_id="ben")
        conv = send("conversation.create", "chat", room, name="Review")["conversation_id"]
        msg = send("message.send", "question", room, conversation_id=conv, body="What changed?")
        reply = send("message.send", "response", room, "ben", conversation_id=conv,
                     body="A new alternative.", reply_to=msg["message_id"])
        return conv, reply["version"]

    room = send("room.create", "start", objective="Compare notes")["room_id"]
    discuss(room)
    notes = [send("artifact.create", name, room, name=name, kind="doc",
                  content=dict(text=name, media_type="text/plain")) for name in ("Plan", "Data")]
    first = notes[0]
    payload = dict(artifact_id=first["artifact_id"], base_revision_id=first["revision_id"],
                   content=dict(text="New plan", media_type="text/plain"))
    pending = send("artifact.propose_revision", "change", room, "ben", **payload)
    replay = send("artifact.propose_revision", "change", room, "ben", **payload)
    state = invoke("ben", "query", dict(type="room.get", room_id=room))
    journal = invoke("ada", "events", None, "--room", room, "--after", "0")["events"]
    other = send("room.create", "discussion", objective="Exchange ideas")["room_id"]
    conv, version = discuss(other)
    send("room.conclude", "finish", other, expected_version=version, reason="Discussion complete")
    host = open_host(root)
    owner = ActorContext("ada")
    closed = host.query(dict(type="room.get", room_id=other), owner)
    transcript = host.query(dict(type="message.list", room_id=other,
                                 payload=dict(conversation_id=conv)), owner)["items"]
    revision = host.query(dict(type="revision.get", room_id=room, payload=dict(
        artifact_id=first["artifact_id"], revision_id=pending["revision_id"])), owner)
    if not all((
        pending == replay, journal == host.events(room, 0, owner), len(journal) == 8,
        [a["accepted_revision_id"] for a in state["artifacts"]] == [n["revision_id"] for n in notes],
        revision["text"] == "New plan", revision["disposition"] == "pending",
        closed["room_status"] == "concluded", closed["reason"] == "Discussion complete",
        not closed["artifacts"], transcript[1]["reply_to"] == transcript[0]["message_id"],
    )):
        raise RuntimeError("Persisted room verification failed")
    print("Verified 2 rooms, 2 unchanged heads, 1 pending revision, 8 first-room events and a closed discussion.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        demo(Path(directory))
