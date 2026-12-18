"""The host alone authorizes commands and publishes their committed results."""
import json
import sqlite3
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from . import blobs
from .domain import (
    ActorContext, Command, CommandResult, Event, Fields, HostError, PAGE, Query,
    QueryResult, canonical, identifier, integer, require, validate,
)
from .storage import connection, initialize, membership, one, project

OWNER_ONLY = {"room.join", "room.conclude", "artifact.create"}


def new_id() -> str:
    return uuid4().hex


def checked(raw: Command | Query, actor: ActorContext, write: bool) -> Fields:
    try:
        return validate(raw, actor, write)
    except (TypeError, ValueError, RecursionError) as exc:
        raise HostError("invalid_input") from exc


def authorize(db: sqlite3.Connection, c: Fields, actor: str, digest: str,
              key: tuple[str, str, str]) -> tuple[sqlite3.Row | None, CommandResult | None]:
    op, p = c["type"], c["payload"]
    state = None
    if op != "room.create":
        room = c["room_id"]
        state = membership(db, room, actor)
        if op in OWNER_ONLY:
            require(state["role"] == "owner" and state["created_by"] == actor, "unauthorized")

    prior = db.execute("""SELECT room_id,digest,response FROM command_record
                       WHERE actor=? AND scope=? AND key=?""", key).fetchone()
    if prior:
        if op == "room.create":
            membership(db, prior["room_id"], actor)
        require(prior["digest"] == digest, "conflict")
        return state, json.loads(prior["response"])
    if state is not None:
        require(state["status"] == "active", "invalid_transition")
        if op == "room.conclude":
            require(state["version"] == p["expected_version"], "conflict")
        elif op == "room.join":
            exists = db.execute("SELECT 1 FROM member WHERE room_id=? AND principal_id=?",
                                (room, p["principal_id"])).fetchone()
            require(not exists, "conflict")
        elif op == "message.send":
            args = (room, p["conversation_id"])
            one(db, "SELECT 1 FROM conversation WHERE room_id=? AND conversation_id=?", *args)
            if p.get("reply_to") is not None:
                one(db, """SELECT 1 FROM message WHERE room_id=? AND conversation_id=?
                        AND message_id=?""", *args, p["reply_to"])
        elif op == "artifact.propose_revision":
            art = one(db, "SELECT accepted_revision_id FROM artifact WHERE room_id=? AND artifact_id=?",
                      room, p["artifact_id"])
            require(p["base_revision_id"] == art[0], "conflict")
    return state, None


def mutate(db: sqlite3.Connection, c: Fields, room: str, actor: str, member: str,
           version: int, now: str, digest: str | None) -> tuple[str, Fields]:
    op, p = c["type"], c["payload"]
    if op == "room.create":
        db.execute("INSERT INTO room VALUES(?,?,?,?,1,'active',NULL)",
                   (room, actor, now, json.dumps(p)))
        db.execute("INSERT INTO member VALUES(?,?,?,'owner',1)", (room, member, actor))
        return "room.created", dict(member_id=member, objective_version=1)
    db.execute("UPDATE room SET version=? WHERE id=?", (version, room))
    if op == "room.join":
        joined = new_id()
        db.execute("INSERT INTO member VALUES(?,?,?,'member',?)",
                   (room, joined, p["principal_id"], version))
        return "member.joined", dict(member_id=joined, principal_id=p["principal_id"])
    if op == "room.conclude":
        db.execute("UPDATE room SET status='concluded', reason=? WHERE id=?", (p["reason"], room))
        return "room.concluded", dict(room_status="concluded")
    if op == "conversation.create":
        conversation = new_id()
        db.execute("INSERT INTO conversation VALUES(?,?,?,?)", (room, conversation, p["name"], version))
        return "conversation.created", dict(conversation_id=conversation)
    if op == "message.send":
        message = new_id()
        db.execute("INSERT INTO message VALUES(?,?,?,?,?,?,?,?)",
                   (room, p["conversation_id"], message, member, p["body"], p.get("reply_to"), now, version))
        return "message.sent", dict(message_id=message, conversation_id=p["conversation_id"],
                                    member_id=member, reply_to=p.get("reply_to"))

    require(op in ("artifact.create", "artifact.propose_revision"))
    initial = op == "artifact.create"
    artifact = new_id() if initial else p["artifact_id"]
    revision = new_id() if digest else None
    if initial:
        db.execute("""INSERT INTO artifact(room_id,artifact_id,name,kind,accepted_revision_id,created)
                    VALUES(?,?,?,?,?,?)""", (room, artifact, p["name"], p["kind"], revision, version))
    if digest:
        content = p["content"]
        db.execute("INSERT INTO blob VALUES(?,?) ON CONFLICT(digest) DO NOTHING",
                   (digest, len(content["text"].encode("utf8"))))
        db.execute("INSERT INTO revision VALUES(?,?,?,?,?,?,?,?,?)",
                   (room, artifact, revision, p.get("base_revision_id"), digest,
                    content["media_type"], member, now, version))
    if initial:
        return "artifact.created", dict(artifact_id=artifact, accepted_revision_id=revision,
                                        revision_id=revision, member_id=member)
    return "artifact.revision.proposed", dict(artifact_id=artifact, revision_id=revision,
                                              base_revision_id=p["base_revision_id"])


def publish(db: sqlite3.Connection, key: tuple[str, str, str], request_digest: str,
            event: Event) -> CommandResult:
    result: CommandResult = dict(status="ok", command_id=event["causation_id"],
                                 room_id=event["room_id"], version=event["sequence"],
                                 event_ids=[event["event_id"]], correlation_id=event["correlation_id"],
                                 **event["payload"])
    db.execute("INSERT INTO event VALUES(?,?,?,?,?)",
               (event["room_id"], event["sequence"], event["event_id"], "room", json.dumps(event)))
    db.execute("INSERT INTO command_record VALUES(?,?,?,?,?,?,?)",
               (*key, event["room_id"], request_digest, json.dumps(result), event["occurred_at"]))
    return result


class Host:
    def __init__(self, data_dir: str | Path):
        try:
            self.root = Path(data_dir).resolve()
            initialize(self.root)
        except (OSError, RuntimeError) as exc:
            raise HostError("unavailable") from exc

    def execute(self, command: Command, actor: ActorContext) -> CommandResult:
        try:
            c = checked(command, actor, True)
            principal = actor.principal_id
            key = (principal, c.get("room_id", ""), c["idempotency_key"])
            request = {k: v for k, v in c.items() if k not in ("idempotency_key", "correlation_id")}
            digest = sha256(canonical(request)).hexdigest()
            blob = None
            if "content" in c["payload"]:
                with connection(self.root) as db:
                    _, prior = authorize(db, c, principal, digest, key)
                    if prior:
                        return prior
                blob = blobs.install(self.root, c["payload"]["content"]["text"].encode("utf8"))

            with connection(self.root) as db:
                db.execute("BEGIN IMMEDIATE")
                state, prior = authorize(db, c, principal, digest, key)
                if prior:
                    return prior
                room = state["id"] if state else new_id()
                member = state["member_id"] if state else new_id()
                version = state["version"] + 1 if state else 1
                now = datetime.now(timezone.utc).isoformat()
                kind, payload = mutate(db, c, room, principal, member, version, now, blob)
                command_id = new_id()
                event: Event = dict(event_id=new_id(), room_id=room, sequence=version,
                                    type=kind, schema_version=1, actor_id=principal,
                                    correlation_id=c.get("correlation_id", command_id),
                                    causation_id=command_id, occurred_at=now,
                                    visibility="room", payload=payload)
                result = publish(db, key, digest, event)
                db.commit()
                return result
        except HostError as exc:
            return {"status": "error", "error": exc.code}
        except (OSError, RuntimeError):
            return {"status": "error", "error": "unavailable"}

    def query(self, query: Query, actor: ActorContext) -> QueryResult:
        try:
            q = checked(query, actor, False)
            with connection(self.root) as db:
                db.execute("BEGIN")
                return {"status": "ok", **project(db, self.root, q, actor.principal_id)}
        except HostError as exc:
            return {"status": "error", "error": exc.code}

    def events(self, room_id: str, after: int, actor: ActorContext) -> list[Event]:
        require(isinstance(actor, ActorContext))
        integer(after)
        with connection(self.root) as db:
            db.execute("BEGIN")
            membership(db, identifier(room_id), identifier(actor.principal_id))
            return [json.loads(row[0]) for row in db.execute(
                """SELECT event_json FROM event WHERE room_id=? AND sequence>?
                   AND visibility='room' ORDER BY sequence LIMIT ?""", (room_id, after, PAGE))]


def open_host(data_dir: str | Path) -> Host:
    return Host(data_dir)
