import React, { useEffect, useRef, useState } from 'react'

type Room = { id: string; name: string; participants: number }

type ChatMessage = { system: boolean; username?: string; message: string }

export function ChatRoom({ room, username, onLeave }: { room: Room; username: string; onLeave: () => void }) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const socketRef = useRef<WebSocket | null>(null)
  const listRef = useRef<HTMLUListElement | null>(null)

  useEffect(() => {
    const url = `ws://localhost:8000/ws/${room.id}?username=${encodeURIComponent(username)}`
    const ws = new WebSocket(url)
    socketRef.current = ws

    ws.onmessage = (ev) => {
      try {
        const payload = JSON.parse(ev.data)
        setMessages((prev) => [...prev, payload])
      } catch {
        // ignore malformed
      }
    }
    ws.onclose = () => {
      setMessages((prev) => [...prev, { system: true, message: 'Disconnected from the server' }])
    }

    return () => {
      ws.onclose = null
      ws.close()
    }
  }, [room.id, username])

  useEffect(() => {
    if (!listRef.current) return
    listRef.current.scrollTop = listRef.current.scrollHeight
  }, [messages])

  function sendMessage() {
    const text = input.trim()
    if (!text || !socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) return
    socketRef.current.send(text)
    setInput('')
  }

  return (
    <div>
      <h2>Room: {room.name}</h2>
      
      <ul ref={listRef} style={{ listStyle: 'none', padding: 0, margin: 0, height: 320, overflow: 'auto', border: '1px solid #eee', borderRadius: 4 }}>
        {messages.map((m, idx) => (
          <li key={idx} style={{ padding: 8, borderBottom: '1px solid #f2f2f2' }}>
            {m.system ? (
              <em>{m.message}</em>
            ) : (
              <span><strong>{m.username}:</strong> {m.message}</span>
            )}
          </li>
        ))}
      </ul>
      <form onSubmit={(e) => { e.preventDefault(); sendMessage() }} style={{ display: 'flex', gap: 8, marginTop: 8 }}>
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Type a message" />
        <button type="submit">Send</button>
        <button onClick={onLeave}>Leave</button>
        <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
        
      </div>
      </form>
    </div>
  )
}
