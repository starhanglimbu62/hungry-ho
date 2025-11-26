import { useState } from 'react'
import { fetchWithAuth } from '../utils/auth'

export default function Onboarding({ navigate }) {
  const [height, setHeight] = useState('170')
  const [weight, setWeight] = useState('70')
  const [age, setAge] = useState('30')
  const [gender, setGender] = useState('male')
  const [activity, setActivity] = useState('moderate')
  const [goal, setGoal] = useState('maintain')
  const [diet, setDiet] = useState('omnivore')
  const [meals, setMeals] = useState('3')
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setLoading(true)
    try {
      const body = {
        height_cm: height,
        current_weight_kg: weight,
        age: age,
        gender,
        activity_level: activity,
        primary_goal: goal,
        diet_type: diet,
        meal_count_per_day: parseInt(meals, 10)
      }
      const r = await fetchWithAuth('/api/users/onboard/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      })
      const data = await r.json()
      if (r.ok) {
        alert('Onboarding complete')
        window.location = '/'
      } else {
        alert('Onboarding failed: ' + JSON.stringify(data))
      }
    } catch (err) {
      alert('Error: ' + err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: '24px auto', padding: 16 }}>
      <h2>Onboarding</h2>
      <form onSubmit={submit}>
        <div><label>Height (cm)</label><input value={height} onChange={e => setHeight(e.target.value)} /></div>
        <div><label>Weight (kg)</label><input value={weight} onChange={e => setWeight(e.target.value)} /></div>
        <div><label>Age</label><input value={age} onChange={e => setAge(e.target.value)} /></div>
        <div><label>Gender</label><input value={gender} onChange={e => setGender(e.target.value)} /></div>
        <div><label>Activity</label><input value={activity} onChange={e => setActivity(e.target.value)} /></div>
        <div><label>Goal</label><input value={goal} onChange={e => setGoal(e.target.value)} /></div>
        <div><label>Diet</label><input value={diet} onChange={e => setDiet(e.target.value)} /></div>
        <div><label>Meals per day</label><input value={meals} onChange={e => setMeals(e.target.value)} /></div>
        <div style={{ marginTop: 12 }}>
          <button type="submit" disabled={loading}>{loading ? 'Saving...' : 'Complete Onboarding'}</button>
        </div>
      </form>
    </div>
  )
}
