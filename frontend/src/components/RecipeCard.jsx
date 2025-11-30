import React from 'react'

export default function RecipeCard({ recipe, onAdd }) {
  // Fallback placeholder image (SVG)
  const PlaceholderImage = () => (
    <svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
      <rect width="100" height="100" fill="#f3f4f6"/>
      <path d="M30 50 L50 30 L70 50 L50 70 Z" fill="#d1d5db" opacity="0.5"/>
      <circle cx="35" cy="35" r="5" fill="#d1d5db" opacity="0.5"/>
    </svg>
  )

  return (
    <div className="rc-card">
      <div className="rc-row">
        <div className="rc-image">
          {recipe.image_url ? (
            <img src={recipe.image_url} alt={recipe.name_english || recipe.title} onError={(e) => {
              e.target.style.display = 'none'
              if (e.target.nextSibling) {
                e.target.nextSibling.style.display = 'block'
              }
            }} />
          ) : null}
          <PlaceholderImage />
        </div>
        <div className="rc-body">
          <div className="rc-title">{recipe.name_english || recipe.title}</div>
          <div className="rc-desc">
            {recipe.cuisine_region || recipe.description || 'Delicious meal'}
          </div>
          <div className="rc-actions">
            <button onClick={() => onAdd && onAdd(recipe)} className="btn">Add</button>
            <a href={recipe.slug ? `/recipes/view/${recipe.id}/` : '#'} className="btn btn-ghost">View</a>
          </div>
        </div>
      </div>
    </div>
  )
}

