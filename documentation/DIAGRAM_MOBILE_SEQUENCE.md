# Mobile App Connection Sequence Diagram - Hungry Ho

```mermaid
sequenceDiagram
    actor User
    participant ExpoApp as Expo Mobile App
    participant Config as backend.js Config
    participant APIService as api.js Service
    participant Django as Django Backend

    Note over User,Django: App Startup Configuration
    User->>ExpoApp: Launch app
    ExpoApp->>Config: Import backend.js
    Config-->>APIService: Backend URL
    APIService->>APIService: Detect environment
    APIService-->>ExpoApp: BaseURL configured

    Note over User,Django: Search for Recipe
    User->>ExpoApp: Enter search query
    ExpoApp->>APIService: searchRecipes()
    APIService->>Django: HTTP request
    Django->>LocalRecipes: Query local recipes dataset (data/local_recipes.json)
    Django-->>APIService: JSON response
    APIService-->>ExpoApp: Parsed recipes
    ExpoApp-->>User: Display results

    Note over User,Django: View Recipe Details
    User->>ExpoApp: Tap recipe card
    ExpoApp->>APIService: getRecipeDetails()
    APIService->>Django: GET /recipes/meal/<id>/
    Django->>Django: Fetch from cache
    Django-->>APIService: Recipe details JSON
    APIService-->>ExpoApp: Parsed recipe
    ExpoApp-->>User: Display full recipe

    Note over User,Django: Health Check
    ExpoApp->>Django: GET /api/ping/
    Django-->>ExpoApp: Status OK
```
