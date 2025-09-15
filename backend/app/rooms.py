from dataclasses import dataclass, field
from typing import Dict, Set, Optional, List
from fastapi import WebSocket
import uuid

@dataclass
class Room:
	id: str
	name: str
	participants: Set[WebSocket] = field(default_factory=set)
	usernames: Dict[WebSocket, str] = field(default_factory=dict)

class RoomManager:
	def __init__(self) -> None:
		self._rooms: Dict[str, Room] = {}

	def create_room(self, name: str) -> Room:
		room_id = str(uuid.uuid4())
		room = Room(id=room_id, name=name)
		self._rooms[room_id] = room
		return room

	def list_rooms(self) -> List[Room]:
		return list(self._rooms.values())

	def get_room(self, room_id: str) -> Optional[Room]:
		return self._rooms.get(room_id)

	async def accept_connection(self, websocket: WebSocket) -> None:
		await websocket.accept()

	async def join_room(self, room_id: str, websocket: WebSocket, username: str) -> None:
		room = self._rooms.get(room_id)
		if room is None:
			raise ValueError("Room not found")
		room.participants.add(websocket)
		room.usernames[websocket] = username

	async def leave_room(self, room_id: str, websocket: WebSocket, username: Optional[str] = None) -> None:
		room = self._rooms.get(room_id)
		if room is None:
			return
		room.participants.discard(websocket)
		room.usernames.pop(websocket, None)

	async def broadcast(self, room_id: str, message: dict) -> None:
		room = self._rooms.get(room_id)
		if room is None:
			return
		dead: List[WebSocket] = []
		for ws in list(room.participants):
			try:
				await ws.send_json(message)
			except Exception:
				dead.append(ws)
		for ws in dead:
			room.participants.discard(ws)
			room.usernames.pop(ws, None)
