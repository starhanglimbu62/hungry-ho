import React from 'react'

export default function TopNav({ onLogout }) {
  return (
    <div className="topnav">
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div className="brand">🍽️ HungryHo</div>
        <nav style={{ display: 'flex', gap: 12, color: '#444' }}>
          <a href="/dashboard" style={{ textDecoration: 'none', color: 'inherit', fontSize: '14px' }}>Dashboard</a>
          <a href="#recipes" style={{ textDecoration: 'none', color: 'inherit', fontSize: '14px' }}>Recipes</a>
          <a href="#plan" style={{ textDecoration: 'none', color: 'inherit', fontSize: '14px' }}>Meal Plan</a>
        </nav>
      </div>
      <button onClick={onLogout} className="btn" style={{ padding: '8px 12px' }}>Logout</button>
    </div>
  )
}

