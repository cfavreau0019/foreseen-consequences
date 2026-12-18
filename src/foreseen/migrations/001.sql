CREATE TABLE room(
    id TEXT PRIMARY KEY, created_by TEXT NOT NULL, created_at TEXT NOT NULL,
    objective_json TEXT NOT NULL, version INTEGER NOT NULL CHECK(version > 0),
    status TEXT NOT NULL CHECK(status IN ('active','concluded')), reason TEXT
);
CREATE TABLE member(
    room_id TEXT REFERENCES room NOT NULL, member_id TEXT NOT NULL,
    principal_id TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('owner','member')),
    joined INTEGER NOT NULL, PRIMARY KEY(room_id,member_id), UNIQUE(room_id,principal_id)
);
CREATE TABLE conversation(
    room_id TEXT REFERENCES room NOT NULL, conversation_id TEXT NOT NULL,
    name TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(room_id,conversation_id)
);
CREATE TABLE message(
    room_id TEXT NOT NULL, conversation_id TEXT NOT NULL, message_id TEXT NOT NULL,
    member_id TEXT NOT NULL, body TEXT NOT NULL, reply_to_id TEXT,
    created_at TEXT NOT NULL, created INTEGER NOT NULL,
    PRIMARY KEY(room_id,conversation_id,message_id),
    FOREIGN KEY(room_id,conversation_id) REFERENCES conversation,
    FOREIGN KEY(room_id,member_id) REFERENCES member,
    FOREIGN KEY(room_id,conversation_id,reply_to_id) REFERENCES message
);
CREATE TABLE artifact(
    room_id TEXT REFERENCES room NOT NULL, artifact_id TEXT NOT NULL,
    name TEXT NOT NULL, kind TEXT NOT NULL, accepted_revision_id TEXT,
    created INTEGER NOT NULL, version INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY(room_id,artifact_id),
    FOREIGN KEY(room_id,artifact_id,accepted_revision_id) REFERENCES revision
        DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE blob(digest TEXT PRIMARY KEY, size INTEGER NOT NULL);
CREATE TABLE revision(
    room_id TEXT NOT NULL, artifact_id TEXT NOT NULL, revision_id TEXT NOT NULL,
    base_revision_id TEXT, digest TEXT NOT NULL REFERENCES blob,
    media_type TEXT NOT NULL, member_id TEXT NOT NULL, created_at TEXT NOT NULL,
    created INTEGER NOT NULL, PRIMARY KEY(room_id,artifact_id,revision_id),
    FOREIGN KEY(room_id,artifact_id) REFERENCES artifact,
    FOREIGN KEY(room_id,artifact_id,base_revision_id) REFERENCES revision,
    FOREIGN KEY(room_id,member_id) REFERENCES member
);
CREATE TABLE event(
    room_id TEXT REFERENCES room NOT NULL, sequence INTEGER NOT NULL,
    event_id TEXT NOT NULL UNIQUE, visibility TEXT NOT NULL,
    event_json TEXT NOT NULL, PRIMARY KEY(room_id,sequence)
);
CREATE TABLE command_record(
    actor TEXT NOT NULL, scope TEXT NOT NULL, key TEXT NOT NULL,
    room_id TEXT REFERENCES room NOT NULL, digest TEXT NOT NULL,
    response TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(actor,scope,key)
);
