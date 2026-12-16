import asyncio

import pytest

from app.rooms import RoomManager


class FakeWebSocket:
	def __init__(self, fail: bool = False) -> None:
		self.fail = fail
		self.sent = []

	async def send_json(self, message: dict) -> None:
		if self.fail:
			raise RuntimeError("connection closed")
		self.sent.append(message)


def test_create_and_list_rooms():
	manager = RoomManager()
	general = manager.create_room("general")
	support = manager.create_room("support")
	assert general.id != support.id
	assert [room.name for room in manager.list_rooms()] == ["general", "support"]
	assert manager.get_room(general.id) is general


def test_get_unknown_room_returns_none():
	assert RoomManager().get_room("missing") is None


def test_join_unknown_room_raises():
	with pytest.raises(ValueError):
		asyncio.run(RoomManager().join_room("missing", FakeWebSocket(), "alice"))


def test_join_and_leave_track_participants():
	manager = RoomManager()
	room = manager.create_room("general")
	alice, bob = FakeWebSocket(), FakeWebSocket()
	asyncio.run(manager.join_room(room.id, alice, "alice"))
	asyncio.run(manager.join_room(room.id, bob, "bob"))
	assert room.participants == {alice, bob}
	assert room.usernames == {alice: "alice", bob: "bob"}

	asyncio.run(manager.leave_room(room.id, bob, "bob"))
	assert room.participants == {alice}
	assert room.usernames == {alice: "alice"}


def test_leave_unknown_room_is_ignored():
	asyncio.run(RoomManager().leave_room("missing", FakeWebSocket()))


def test_broadcast_reaches_every_participant():
	manager = RoomManager()
	room = manager.create_room("general")
	other = manager.create_room("other")
	alice, bob, carol = FakeWebSocket(), FakeWebSocket(), FakeWebSocket()
	asyncio.run(manager.join_room(room.id, alice, "alice"))
	asyncio.run(manager.join_room(room.id, bob, "bob"))
	asyncio.run(manager.join_room(other.id, carol, "carol"))

	message = {"system": False, "username": "alice", "message": "hi"}
	asyncio.run(manager.broadcast(room.id, message))
	assert alice.sent == [message]
	assert bob.sent == [message]
	assert carol.sent == []


def test_broadcast_drops_failed_connections():
	manager = RoomManager()
	room = manager.create_room("general")
	alive, dead = FakeWebSocket(), FakeWebSocket(fail=True)
	asyncio.run(manager.join_room(room.id, alive, "alice"))
	asyncio.run(manager.join_room(room.id, dead, "bob"))

	asyncio.run(manager.broadcast(room.id, {"system": True, "message": "hello"}))
	assert alive.sent == [{"system": True, "message": "hello"}]
	assert room.participants == {alive}
	assert room.usernames == {alive: "alice"}
