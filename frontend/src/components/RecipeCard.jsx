import React from 'react'

export default function RecipeCard({ recipe, onAdd }) {
  return (
    <div className="rc-card">
      <div className="rc-row">
        <div className="rc-image">
          {recipe.image_url && <img src={recipe.image_url} alt={recipe.name_english || recipe.title} />}
        </div>
        <div className="rc-body">
          <div className="rc-title">{recipe.name_english || recipe.title}</div>
          <div className="rc-desc">{recipe.description || recipe.estimated_cost_npr || ''}</div>
          <div className="rc-actions">
            <button onClick={() => onAdd && onAdd(recipe)} className="btn">Add</button>
            <a href={recipe.slug ? `/recipes/view/${recipe.id}/` : '#'} className="btn btn-ghost">View</a>
          </div>
        </div>
      </div>
    </div>
  )
}
