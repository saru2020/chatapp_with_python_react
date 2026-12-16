import React, { useEffect, useMemo, useRef, useState } from 'react'
import { RoomList } from './components/RoomList'
import { CreateRoomForm } from './components/CreateRoomForm'
import { UsernameInput } from './components/UsernameInput'
import { ChatRoom } from './components/ChatRoom'

type Room = { id: string; name: string; participants: number }

const API_BASE = 'http://localhost:8000'

export default function App() {
  const [rooms, setRooms] = useState<Room[]>([])
  const [username, setUsername] = useState('')
  const [activeRoom, setActiveRoom] = useState<Room | null>(null)
  const [serverDown, setServerDown] = useState(false)
  const pollTimer = useRef<number | null>(null)

  const canJoin = useMemo(() => username.trim().length > 0, [username])

  async function loadRooms() {
    try {
      const res = await fetch(`${API_BASE}/rooms`)
      if (!res.ok) throw new Error(`GET /rooms returned ${res.status}`)
      setRooms(await res.json())
      setServerDown(false)
    } catch {
      setServerDown(true)
    }
  }

  async function createRoom(name: string) {
    try {
      const res = await fetch(`${API_BASE}/rooms`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name }),
      })
      if (!res.ok) return
      await loadRooms()
    } catch {
      setServerDown(true)
    }
  }

  useEffect(() => {
    loadRooms()
    pollTimer.current = window.setInterval(loadRooms, 2000)
    return () => {
      if (pollTimer.current) window.clearInterval(pollTimer.current)
    }
  }, [])

  return (
    <div style={{ maxWidth: 960, margin: '0 auto', padding: 16, fontFamily: 'system-ui, sans-serif' }}>
      <h1>Realtime Chat</h1>

      {activeRoom ? (
        <ChatRoom room={activeRoom} username={username.trim()} onLeave={() => setActiveRoom(null)} />
      ) : (
        <>
          <UsernameInput value={username} onChange={setUsername} />
          {serverDown && <p role="alert" style={{ color: '#b00020' }}>Cannot reach the chat server at {API_BASE}.</p>}
          <CreateRoomForm onCreate={createRoom} />
          <RoomList rooms={rooms} onJoin={(room) => canJoin && setActiveRoom(room)} canJoin={canJoin} />
        </>
      )}
    </div>
  )
}
