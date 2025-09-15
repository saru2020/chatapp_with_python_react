from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from .rooms import RoomManager

app = FastAPI(title="Chat App Backend", version="0.1.0")

origins = [
	"http://localhost:5173",
	"http://127.0.0.1:5173",
]

app.add_middleware(
	CORSMiddleware,
	allow_origins=origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

room_manager = RoomManager()

class CreateRoomRequest(BaseModel):
	name: str

class RoomResponse(BaseModel):
	id: str
	name: str
	participants: int

@app.get("/rooms", response_model=List[RoomResponse])
async def list_rooms() -> List[RoomResponse]:
	rooms = room_manager.list_rooms()
	return [RoomResponse(id=r.id, name=r.name, participants=len(r.participants)) for r in rooms]

@app.post("/rooms", response_model=RoomResponse)
async def create_room(payload: CreateRoomRequest) -> RoomResponse:
	room = room_manager.create_room(payload.name)
	return RoomResponse(id=room.id, name=room.name, participants=0)

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: Optional[str] = None):
	if username is None or username.strip() == "":
		await websocket.close(code=1008)  # policy violation
		return
	await room_manager.accept_connection(websocket)
	try:
		room = room_manager.get_room(room_id)
		if room is None:
			await websocket.close(code=1003)
			return
		await room_manager.join_room(room_id, websocket, username)
		await room_manager.broadcast(room_id, {"system": True, "message": f"{username} joined"})
		while True:
			message_text = await websocket.receive_text()
			await room_manager.broadcast(room_id, {"system": False, "username": username, "message": message_text})
	except WebSocketDisconnect:
		await room_manager.leave_room(room_id, websocket, username)
		await room_manager.broadcast(room_id, {"system": True, "message": f"{username} left"})
	except Exception:
		await room_manager.leave_room(room_id, websocket, username)
		raise
