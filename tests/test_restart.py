from foreseen import ActorContext, open_host


def test_create_replay_after_restart(tmp_path):
    actor = ActorContext("alice")
    request = dict(type="room.create", schema_version=1, idempotency_key="first",
                   payload={"objective": "Keep this", "constraints": ["must persist"]})
    created = open_host(tmp_path).execute(request, actor)
    assert created["status"] == "ok"
    host = open_host(tmp_path)
    assert host.execute(dict(request, correlation_id="again"), actor) == created
    room = created["room_id"]
    assert host.query(dict(type="room.get", room_id=room), actor)["objective"] == "Keep this"
    assert len(list(host.events(room, 0, actor))) == 1
