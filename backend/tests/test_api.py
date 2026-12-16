import pytest
from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient

from app import main
from app.rooms import RoomManager


@pytest.fixture
def client(monkeypatch):
	monkeypatch.setattr(main, "room_manager", RoomManager())
	return TestClient(main.app)


def create_room(client, name="general"):
	response = client.post("/rooms", json={"name": name})
	assert response.status_code == 200
	return response.json()


def test_rooms_start_empty(client):
	response = client.get("/rooms")
	assert response.status_code == 200
	assert response.json() == []


def test_created_room_is_listed(client):
	room = create_room(client)
	assert room["name"] == "general"
	assert room["participants"] == 0
	assert client.get("/rooms").json() == [room]


def test_create_room_requires_a_name(client):
	assert client.post("/rooms", json={}).status_code == 422


@pytest.mark.parametrize("query", ["", "?username=", "?username=%20%20"])
def test_websocket_rejects_a_missing_username(client, query):
	room = create_room(client)
	with pytest.raises(WebSocketDisconnect) as closed:
		with client.websocket_connect(f"/ws/{room['id']}{query}"):
			pass
	assert closed.value.code == 1008


def test_websocket_closes_for_an_unknown_room(client):
	create_room(client)
	with client.websocket_connect("/ws/missing?username=alice") as alice:
		with pytest.raises(WebSocketDisconnect) as closed:
			alice.receive_json()
	assert closed.value.code == 1003


def test_messages_are_broadcast_to_the_room(client):
	room = create_room(client)
	with client.websocket_connect(f"/ws/{room['id']}?username=alice") as alice:
		assert alice.receive_json() == {"system": True, "message": "alice joined"}

		with client.websocket_connect(f"/ws/{room['id']}?username=bob") as bob:
			assert bob.receive_json() == {"system": True, "message": "bob joined"}
			assert alice.receive_json() == {"system": True, "message": "bob joined"}
			assert client.get("/rooms").json()[0]["participants"] == 2

			alice.send_text("hello")
			hello = {"system": False, "username": "alice", "message": "hello"}
			assert alice.receive_json() == hello
			assert bob.receive_json() == hello

		assert alice.receive_json() == {"system": True, "message": "bob left"}
		assert client.get("/rooms").json()[0]["participants"] == 1
