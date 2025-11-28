import React from 'react'

export default function TopNav({ onLogout }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '12px 20px', borderBottom: '1px solid #eee', background: '#fff' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{ fontWeight: 700, fontSize: 18 }}>HungryHo</div>
        <nav style={{ display: 'flex', gap: 12, color: '#444' }}>
          <a href="/dashboard" style={{ textDecoration: 'none', color: 'inherit' }}>Dashboard</a>
          <a href="#recipes" style={{ textDecoration: 'none', color: 'inherit' }}>Recipes</a>
          <a href="#plan" style={{ textDecoration: 'none', color: 'inherit' }}>Meal Plan</a>
        </nav>
      </div>
      <div>
        <button onClick={onLogout} style={{ padding: '8px 12px' }}>Logout</button>
      </div>
    </div>
  )
}
