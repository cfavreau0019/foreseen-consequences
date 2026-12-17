"""Connections live for one operation. Every projected row is scoped by the host."""
import json
import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path
from typing import Iterator

from . import blobs
from .domain import Fields, HostError, PAGE, require


@contextmanager
def connection(root: Path) -> Iterator[sqlite3.Connection]:
    try:
        with closing(sqlite3.connect(root / "state.sqlite3", timeout=2,
                                     isolation_level=None)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            yield db
    except (sqlite3.Error, OSError, RuntimeError, UnicodeError) as exc:
        raise HostError("unavailable") from exc


def initialize(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    with connection(root) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        require(version in (0, 1), "unavailable")
        if version == 0:
            sql = (Path(__file__).parent / "migrations/001.sql").read_text("utf8")
            # executescript would implicitly commit the transaction before the DDL.
            statement = ""
            for line in sql.splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            require(not statement.strip(), "unavailable")
            db.execute("PRAGMA user_version=1")
        db.commit()


def one(db: sqlite3.Connection, sql: str, *args: object) -> sqlite3.Row:
    row = db.execute(sql, args).fetchone()
    require(row is not None, "not_found")
    return row


def membership(db: sqlite3.Connection, room: str, actor: str) -> sqlite3.Row:
    return one(db, """SELECT r.*, m.member_id, m.role FROM room r JOIN member m
                      ON r.id=m.room_id WHERE r.id=? AND m.principal_id=?""", room, actor)


def page(db: sqlite3.Connection, sql: str, args: tuple, p: Fields) -> Fields:
    limit = p.get("limit", PAGE)
    rows = db.execute(sql, (*args, p.get("after", 0), limit + 1)).fetchall()
    return dict(items=[dict(r) for r in rows[:limit]],
                next_after=rows[limit - 1]["cursor"] if len(rows) > limit else None)


def project(db: sqlite3.Connection, root: Path, q: Fields, actor: str) -> Fields:
    op, p = q["type"], q["payload"]
    if op == "room.list":
        return page(db, """SELECT r.rowid cursor, r.id room_id, r.status, r.version, m.role
            FROM room r JOIN member m ON r.id=m.room_id
            WHERE m.principal_id=? AND r.rowid>? ORDER BY r.rowid LIMIT ?""", (actor,), p)
    room = q["room_id"]
    state = membership(db, room, actor)
    if op == "room.get":
        result = dict(state)
        result.update(json.loads(result.pop("objective_json")))
        result.update(room_id=result.pop("id"), room_status=result.pop("status"), objective_version=1)
        # All three lists use the same monotonically increasing room version.
        for name, sql in {
            "members": "SELECT joined cursor,member_id,principal_id,role FROM member",
            "conversations": "SELECT created cursor,conversation_id,name FROM conversation",
            "artifacts": "SELECT created cursor,artifact_id,name,kind,accepted_revision_id,version FROM artifact",
        }.items():
            column = "joined" if name == "members" else "created"
            batch = page(db, sql + f" WHERE room_id=? AND {column}>? ORDER BY {column} LIMIT ?",
                         (room,), p)
            result[name] = batch["items"]
            result[name + "_next_after"] = batch["next_after"]
        return result
    if op == "message.list":
        args = (room, p["conversation_id"])
        one(db, "SELECT 1 FROM conversation WHERE room_id=? AND conversation_id=?", *args)
        return page(db, """SELECT created cursor,message_id,member_id,body,reply_to_id reply_to,
            created_at FROM message WHERE room_id=? AND conversation_id=? AND created>?
            ORDER BY created LIMIT ?""", args, p)
    args = (room, p["artifact_id"])
    one(db, "SELECT 1 FROM artifact WHERE room_id=? AND artifact_id=?", *args)
    sql = """SELECT r.created cursor,r.artifact_id,r.revision_id,r.base_revision_id,r.digest,
        b.size,r.media_type,r.member_id,r.created_at,
        CASE WHEN a.accepted_revision_id=r.revision_id THEN 'accepted' ELSE 'pending' END disposition
        FROM revision r JOIN blob b USING(digest) JOIN artifact a USING(room_id,artifact_id)
        WHERE r.room_id=? AND r.artifact_id=?"""
    if op == "revision.list":
        return page(db, sql + " AND r.created>? ORDER BY r.created LIMIT ?", args, p)
    row = dict(one(db, sql + " AND r.revision_id=?", *args, p["revision_id"]))
    path = blobs.location(root, row["digest"])
    row["text"] = blobs.verify(path, row["digest"], row["size"]).decode("utf8")
    return row
