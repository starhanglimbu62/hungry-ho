# Recipe Discovery Sequence Diagram - Hungry Ho

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django as Django Backend
    participant Cache as Cache Layer
    participant LocalRecipes as Local dataset (data/local_recipes.json)

    User->>Browser: Opens Hungry Ho
    Browser->>Django: GET /
    Django->>Cache: Check cached recipes
    alt Cache empty
        Django->>LocalRecipes: Read random meals from local dataset
        LocalRecipes-->>Django: Meal data JSON
        Django->>Cache: Store meals (3600s TTL)
    else Cache hit
        Cache-->>Django: Return cached meals
    end
    Django->>Browser: Render home.html
    Browser-->>User: Display dashboard

    User->>Browser: Click on recipe
    Browser->>Django: GET /recipes/meal/<id>/
    Django->>Cache: Check meal details
    alt Not cached
        Django->>LocalRecipes: Lookup meal details by id
        LocalRecipes-->>Django: Full meal data
        Django->>Django: Parse ingredients
        Django->>Cache: Cache meal (3600s TTL)
    end
    Django->>Browser: Render view_meal.html
    Browser-->>User: Display full recipe

    User->>Browser: Click Print Recipe
    Browser->>Browser: Print dialog
    Browser-->>User: Print recipe
```
