import React from 'react'

type Room = { id: string; name: string; participants: number }

export function RoomList({ rooms, onJoin, canJoin }: { rooms: Room[]; onJoin: (room: Room) => void; canJoin: boolean }) {
  return (
    <div>
      <h2>Available Rooms</h2>
      {rooms.length === 0 && <p>No rooms yet. Create one!</p>}
      <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
        {rooms.map((room) => (
          <li key={room.id} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 0', borderBottom: '1px solid #eee' }}>
            <span style={{ flex: 1 }}>{room.name} <small>({room.participants} online)</small></span>
            <button onClick={() => onJoin(room)} disabled={!canJoin}>Join</button>
          </li>
        ))}
      </ul>
    </div>
  )
}
