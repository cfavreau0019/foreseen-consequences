"""Public wire types. Requests and results are ordinary JSON dictionaries."""
import json
from dataclasses import dataclass
from typing import Any, Literal, NotRequired, TypedDict

MAX_BYTES = 1_048_576
PAGE = 50
Fields = dict[str, Any]
ErrorCode = Literal["invalid_input", "not_found", "unauthorized", "conflict",
                    "invalid_transition", "unavailable"]


@dataclass(frozen=True)
class ActorContext:
    principal_id: str


class Command(TypedDict):
    type: str
    schema_version: int
    idempotency_key: str
    payload: Fields
    room_id: NotRequired[str]
    correlation_id: NotRequired[str]


class Query(TypedDict):
    type: str
    room_id: NotRequired[str]
    payload: NotRequired[Fields]
    schema_version: NotRequired[int]


class QueryResult(TypedDict):
    status: Literal["ok", "error"]
    error: NotRequired[ErrorCode]


class CommandResult(QueryResult, total=False):
    command_id: str
    room_id: str
    version: int
    correlation_id: str
    event_ids: list[str]


class Event(TypedDict):
    event_id: str
    room_id: str
    sequence: int
    type: str
    schema_version: int
    actor_id: str
    correlation_id: str
    causation_id: str
    occurred_at: str
    visibility: str
    payload: Fields


class HostError(Exception):
    def __init__(self, code: ErrorCode):
        super().__init__(code)
        self.code = code


def require(condition: object, code: ErrorCode = "invalid_input") -> None:
    if not condition:
        raise HostError(code)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf8")


def identifier(value: Any) -> str:
    require(isinstance(value, str) and value.strip() and len(value) <= 256)
    require(not any(0xD800 <= ord(c) <= 0xDFFF for c in value))
    return value


def integer(value: Any, minimum: int = 0, maximum: int = 2**63 - 1) -> int:
    require(type(value) is int and minimum <= value <= maximum)
    return value


def fields(data: Fields, required: str, optional: str = "") -> None:
    keys = set(required.split())
    require(type(data) is dict and keys <= data.keys() <= keys.union(optional.split()))


# Only string values are allowed except for the explicitly handled fields below.
COMMANDS = {
    "room.create": ("objective", "context constraints outcomes"),
    "room.join": ("principal_id", ""),
    "conversation.create": ("name", ""),
    "message.send": ("conversation_id body", "reply_to"),
    "artifact.create": ("name kind", "content"),
    "artifact.propose_revision": ("artifact_id base_revision_id content", ""),
    "room.conclude": ("expected_version reason", ""),
}
QUERIES = {
    "room.list": "", "room.get": "", "message.list": "conversation_id",
    "revision.list": "artifact_id", "revision.get": "artifact_id revision_id",
}


def validate(raw: Command | Query, actor: ActorContext, write: bool) -> Fields:
    require(isinstance(actor, ActorContext))
    identifier(actor.principal_id)
    require(isinstance(raw, dict))
    encoded = canonical(raw)
    require(len(encoded) <= MAX_BYTES)
    data = json.loads(encoded)  # private snapshot for validation, hashing and execution
    op = identifier(data.get("type"))
    require(op in (COMMANDS if write else QUERIES))
    scope = "" if op in ("room.create", "room.list") else " room_id"
    if write:
        fields(data, "type schema_version payload idempotency_key" + scope, "correlation_id")
        identifier(data["idempotency_key"])
        if "correlation_id" in data:
            identifier(data["correlation_id"])
        required, optional = COMMANDS[op]
    else:
        fields(data, "type" + scope, "schema_version payload")
        required = QUERIES[op]
        optional = "" if op == "revision.get" else "after limit"
    integer(data.get("schema_version", 1), 1, 1)
    if scope:
        identifier(data["room_id"])
    p = data.setdefault("payload", {})
    fields(p, required, optional)
    for key, value in p.items():
        if key == "content":
            fields(value, "text media_type")
            identifier(value["media_type"])
            require(isinstance(value["text"], str))
        elif key in ("constraints", "outcomes"):
            require(isinstance(value, list) and all(isinstance(x, str) and x.strip() for x in value))
        elif key in ("body", "objective", "context", "reason"):
            require(isinstance(value, str) and value.strip())
        elif key in ("base_revision_id", "reply_to") and value is None:
            continue
        elif key == "expected_version":
            integer(value, 1)
        elif key == "after":
            integer(value)
        elif key == "limit":
            integer(value, 1, PAGE)
        else:
            identifier(value)
    return data
