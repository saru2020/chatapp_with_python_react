import React from 'react'

export function UsernameInput({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, margin: '12px 0' }}>
      <label htmlFor="username"><strong>Username</strong></label>
      <input
        id="username"
        placeholder="Enter your name"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  )
}
