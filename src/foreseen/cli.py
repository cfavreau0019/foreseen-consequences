import argparse
import json
import sys

from . import ActorContext, HostError, open_host
from .domain import MAX_BYTES, Fields, require


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise HostError("invalid_input")


def unique(pairs: list[tuple]) -> Fields:
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def run() -> Fields:
    parser = Parser(allow_abbrev=False)
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--actor", required=True)
    subs = parser.add_subparsers(dest="operation", required=True)
    subs.add_parser("execute")
    subs.add_parser("query")
    events = subs.add_parser("events", allow_abbrev=False)
    events.add_argument("--room", required=True)
    events.add_argument("--after", type=int, default=0)
    args = parser.parse_args()
    actor = ActorContext(args.actor)
    host = open_host(args.data_dir)
    if args.operation == "events":
        return dict(status="ok", events=host.events(args.room, args.after, actor))
    raw = sys.stdin.buffer.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES)
    data = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    if args.operation == "execute":
        return host.execute(data, actor)
    return host.query(data, actor)


def main() -> int:
    try:
        result = run()
    except HostError as exc:
        result = dict(status="error", error=exc.code)
    except (ValueError, RecursionError):
        result = dict(status="error", error="invalid_input")
    print(json.dumps(result))
    return int(result["status"] != "ok")


if __name__ == "__main__":
    sys.exit(main())
