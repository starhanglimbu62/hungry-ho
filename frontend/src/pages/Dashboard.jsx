import React, { useEffect, useState } from 'react'
import TopNav from '../components/TopNav'
import MealPlanSidebar from '../components/MealPlanSidebar'
import RecipeCard from '../components/RecipeCard'
import { fetchWithAuth } from '../utils/auth'

export default function Dashboard({ navigate, onLogout }) {
  const [recipes, setRecipes] = useState([])
  const [plan, setPlan] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    async function load() {
      setLoading(true)
      try {
        // Fetch discover recipes
        const r = await fetchWithAuth('/api/recipes/discover/')
        const recipesJson = await r.json()
        if (!cancelled) setRecipes(recipesJson || [])

        // Fetch current meal plans (take the most recent)
        const mp = await fetchWithAuth('/api/mealplans/')
        const planJson = await mp.json()
        if (!cancelled) {
          if (Array.isArray(planJson) && planJson.length > 0) {
            // take first plan's days -> flatten meals for sidebar display
            const days = planJson[0].days || []
            const flattened = []
            days.forEach(d => {
              (d.meals || []).forEach(m => flattened.push({ title: `${m.meal_type} - ${m.recipe?.name_english || m.recipe?.name}`, time: '' }))
            })
            setPlan(flattened)
          } else {
            setPlan([])
          }
        }
      } catch (e) {
        console.error('Failed to load dashboard data', e)
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    load()
    return () => { cancelled = true }
  }, [])

  async function handleAddRecipe(recipe) {
    try {
      // Attempt to add recipe to user's current meal plan by creating a Meal.
      // We need a target meal_plan_day id. For simplicity, create or use today's plan.
      const mealplansRes = await fetchWithAuth('/api/mealplans/')
      const mealplans = await mealplansRes.json()
      let targetDayId = null

      if (Array.isArray(mealplans) && mealplans.length > 0) {
        const firstPlan = mealplans[0]
        if (firstPlan.days && firstPlan.days.length > 0) {
          targetDayId = firstPlan.days[0].id
        }
      }

      if (!targetDayId) {
        // generate a meal plan (server will return created plan)
        const gen = await fetchWithAuth('/api/mealplans/generate/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ days: 7, meals_per_day: 3 }) })
        if (!gen.ok) throw new Error('Failed to generate meal plan')
        const genJson = await gen.json()
        targetDayId = genJson.days && genJson.days[0] && genJson.days[0].id
      }

      if (!targetDayId) throw new Error('No target meal day found')

      // Create meal
      const payload = { meal_plan_day: targetDayId, recipe: recipe.id || recipe.id, meal_type: 'lunch' }
      const create = await fetchWithAuth('/api/meals/', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      if (!create.ok) {
        const err = await create.text()
        alert('Failed to add to plan: ' + err)
        return
      }
      alert('Added to plan')
      // refresh plan
      const mp = await fetchWithAuth('/api/mealplans/')
      const planJson = await mp.json()
      if (Array.isArray(planJson) && planJson.length > 0) {
        const days = planJson[0].days || []
        const flattened = []
        days.forEach(d => {
          (d.meals || []).forEach(m => flattened.push({ title: `${m.meal_type} - ${m.recipe?.name_english || m.recipe?.name}`, time: '' }))
        })
        setPlan(flattened)
      }
    } catch (e) {
      console.error(e)
      alert('Error adding recipe to plan: ' + e.message)
    }
  }

  return (
    <div className="dashboard-root">
      <TopNav onLogout={onLogout} />
      <div className="dashboard-main">
        <MealPlanSidebar plan={plan} />
        <main className="dashboard-content">
          <section className="section">
            <h2>Meal Planner</h2>
            {loading && <div>Loading...</div>}
            {!loading && (
              <div className="grid-grid">
                {recipes.map((r) => (
                  <RecipeCard key={r.id} recipe={r} onAdd={handleAddRecipe} />
                ))}
              </div>
            )}
          </section>

          <section id="recipes" className="section">
            <h3>All Recipes</h3>
            <div className="grid-grid-sm">
              {recipes.slice(0, 8).map((r) => (
                <RecipeCard key={r.id} recipe={r} onAdd={handleAddRecipe} />
              ))}
            </div>
          </section>
        </main>
      </div>
    </div>
  )
}
