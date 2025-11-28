import React from 'react'

export default function MealPlanSidebar({ plan = [] }) {
  return (
    <aside style={{ width: 300, padding: 16, borderRight: '1px solid #eee', background: '#fafafa', height: 'calc(100vh - 56px)', boxSizing: 'border-box' }}>
      <h3 style={{ marginTop: 0 }}>Today's Plan</h3>
      {plan.length === 0 && <div style={{ color: '#666' }}>No meals planned yet.</div>}
      <ul style={{ listStyle: 'none', padding: 0, marginTop: 12 }}>
        {plan.map((m, i) => (
          <li key={i} style={{ padding: '8px 0', borderBottom: '1px solid #eee' }}>
            <div style={{ fontWeight: 600 }}>{m.title}</div>
            <div style={{ color: '#666', fontSize: 13 }}>{m.time}</div>
          </li>
        ))}
      </ul>
      <div style={{ marginTop: 12 }}>
        <button style={{ width: '100%', padding: '8px' }}>Edit Plan</button>
      </div>
    </aside>
  )
}
