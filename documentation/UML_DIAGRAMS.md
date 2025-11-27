# Hungry Ho - UML Diagrams

## Class Diagram

```mermaid
classDiagram
    class User {
        -id: int
        -username: string
        -email: string
        -password: string
        -date_joined: datetime
        +create_user()
        +authenticate()
    }

    class UserProfile {
        -id: int
        -user: User
        -dietary_preferences: list
        -allergies: list
        -bio: string
        +update_preferences()
    }

    class Recipe {
        -id: int
        -name: string
        -mood_category: string
        -calories: int
        -instructions: text
        -image_url: string
        -nutrition: json
        -created_at: datetime
        +get_nutrition_info()
    }

    class RecipeSuggestion {
        -id: int
        -user: User
        -recipe: Recipe
        -created_at: datetime
        +save_recipe()
    }

    class EmotionLog {
        -id: int
        -user: User
        -emotion: string
        -confidence: int
        -timestamp: datetime
        +log_emotion()
        +get_history()
    }

    class MealPlan {
        -id: int
        -user: User
        -date: date
        -notes: text
        -created_at: datetime
        +create_plan()
        +update_plan()
    }

    class Ingredient {
        -id: int
        -name: string
        -nutrition_data: json
        +get_nutrition()
    }

    class UserPantry {
        -id: int
        -user: User
        -ingredient: Ingredient
        -quantity: float
        -expiry: date
        +add_item()
        +remove_item()
        +check_expiry()
    }

    class Nutrition {
        -id: int
        -user: User
        -date: date
        -calories_consumed: float
        -protein: float
        -carbs: float
        -fat: float
        +track_nutrition()
        +calculate_daily_totals()
    }

    class Meal {
        -idMeal: string
        -strMeal: string
        -strMealThumb: string
        -strCategory: string
        -strArea: string
        -strInstructions: text
        -strTags: string
        -strYoutube: string
        -strSource: string
        -ingredients: list
        +get_details()
        +parse_ingredients()
    }

    User "1" -- "1" UserProfile
    User "1" -- "*" RecipeSuggestion
    User "1" -- "*" EmotionLog
    User "1" -- "*" MealPlan
    User "1" -- "*" UserPantry
    User "1" -- "*" Nutrition
    Recipe "1" -- "*" RecipeSuggestion
    Recipe "*" -- "*" Ingredient
    UserPantry "*" -- "1" Ingredient
    Meal "1" -- "*" Recipe
```

---

## Authentication Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django as Django Backend
    participant Database as SQLite DB
    participant Sessions as Session Store

    Note over User,Sessions: User Registration
    User->>Browser: Fills registration form
    Browser->>Django: POST /register
    Django->>Database: Query for existing user
    Database-->>Django: No user found
    Django->>Django: Hash password & create User
    Django->>Database: Save new User
    Database-->>Django: User created

    Note over User,Sessions: User Login
    User->>Browser: Enter username & password
    Browser->>Django: POST /login
    Django->>Database: Query User by username
    Database-->>Django: User found
    Django->>Django: Verify password hash
    alt Password matches
        Django->>Sessions: Create session token
        Sessions-->>Django: Session stored
        Django->>Browser: Set cookie & redirect
        Browser-->>User: Logged in
    else Password incorrect
        Django->>Browser: Display error
        Browser-->>User: Invalid credentials
    end

    Note over User,Sessions: Protected Page Access
    User->>Browser: Click Profile link
    Browser->>Django: GET /profile
    Django->>Sessions: Verify session
    Sessions-->>Django: Session valid
    Django->>Database: Query UserProfile
    Database-->>Django: User data
    Django->>Browser: Render profile.html
    Browser-->>User: Display profile
```

---

## Recipe Discovery Sequence Diagram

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

---

## Mobile App Connection Sequence Diagram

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
    Django->>LocalRecipes: Query local recipes dataset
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

---

## System Architecture Overview

```mermaid
graph TB
    subgraph Client["Client Layer"]
        WEB["Web Browser"]
        MOBILE["Expo Mobile App"]
        PWA["PWA Install"]
    end

    subgraph Backend["Django Backend"]
        VIEWS["Views & Routes"]
        CACHE["Cache Layer"]
        DB["SQLite Database"]
    end

    subgraph External["External Services"]
        MEAL["Local recipe dataset (data/local_recipes.json)"]
    end

    WEB -->|HTTP/HTTPS| VIEWS
    MOBILE -->|HTTP/REST| VIEWS
    PWA -->|Offline First| VIEWS
    VIEWS -->|Query/Store| DB
    VIEWS -->|Get/Set| CACHE
    VIEWS -->|Read| MEAL
    CACHE -->|Cache Hit| VIEWS
    DB -->|Retrieve| VIEWS
```
