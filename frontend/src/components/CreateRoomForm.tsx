import React, { useState } from 'react'

export function CreateRoomForm({ onCreate }: { onCreate: (name: string) => void }) {
  const [name, setName] = useState('')
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        const trimmed = name.trim()
        if (trimmed.length === 0) return
        onCreate(trimmed)
        setName('')
      }}
      style={{ display: 'flex', gap: 8, marginBottom: 16 }}
    >
      <input placeholder="Room name" value={name} onChange={(e) => setName(e.target.value)} />
      <button type="submit">Create</button>
    </form>
  )
}
