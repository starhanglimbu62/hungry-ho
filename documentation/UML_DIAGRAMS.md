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

## Authentication Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django as Django Backend
    participant Database as SQLite DB
    participant Sessions as Session Store

    rect rgb(200, 150, 255)
    note right of User: User Registration
    User->>Browser: Fills registration form
    Browser->>Django: POST /register
    Django->>Django: Validate input
    Django->>Database: Query for existing user
    Database-->>Django: No user found
    Django->>Django: Hash password & create User
    Django->>Database: Save new User
    Database-->>Django: User created
    Django->>Database: Create UserProfile
    Database-->>Django: UserProfile created
    Django->>Browser: Redirect to login
    Browser-->>User: Success message
    end

    rect rgb(150, 200, 255)
    note right of User: User Login
    User->>Browser: Enter username & password
    Browser->>Django: POST /login
    Django->>Database: Query User by username
    Database-->>Django: User found
    Django->>Django: Verify password hash
    
    alt Password matches
        Django->>Sessions: Create session token
        Sessions-->>Django: Session stored
        Django->>Browser: Set cookie & redirect
        Browser-->>User: Logged in!
    else Password incorrect
        Django->>Browser: Display error
        Browser-->>User: Invalid credentials
    end
    end

    rect rgb(150, 255, 200)
    note right of User: Access Protected Page
    User->>Browser: Click Profile link
    Browser->>Django: GET /profile
    Django->>Sessions: Verify session
    Sessions-->>Django: Session valid
    Django->>Database: Query UserProfile
    Database-->>Django: User data
    Django->>Browser: Render profile.html
    Browser-->>User: Display profile
    end

    rect rgb(255, 200, 150)
    note right of User: User Logout
    User->>Browser: Click Logout
    Browser->>Django: GET /logout
    Django->>Sessions: Invalidate session
    Sessions-->>Django: Session destroyed
    Django->>Browser: Clear cookie
    Browser-->>User: Logged out
    end
```

## Recipe Discovery Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Django as Django Backend
    participant Cache as Cache Layer
    participant TheMealDB as TheMealDB API
    participant Database as SQLite DB

    User->>Browser: Opens Hungry Ho
    Browser->>Django: GET /
    Django->>Cache: Check cached recipes
    alt Cache empty
        Django->>TheMealDB: Fetch random meals
        TheMealDB-->>Django: Meal data JSON
        Django->>Cache: Store meals (TTL: 3600s)
    end
    Django->>Browser: Render home.html
    Browser-->>User: Display recipe dashboard

    User->>Browser: Click on recipe
    Browser->>Django: GET /recipes/meal/<meal_id>/
    Django->>Cache: Check meal details
    alt Not in cache
        Django->>TheMealDB: Lookup meal details
        TheMealDB-->>Django: Full meal data
        Django->>Django: Parse ingredients<br/>Split instructions
        Django->>Cache: Cache meal (TTL: 3600s)
    end
    Django->>Browser: Render view_meal.html
    Browser-->>User: Display full recipe page

    User->>Browser: Click Print Recipe
    Browser->>Browser: Trigger print dialog
    Browser-->>User: Print recipe
```

## Mobile App Connection Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant ExpoApp as Expo Mobile App
    participant Config as backend.js Config
    participant APIService as api.js Service
    participant Django as Django Backend

    rect rgb(200, 150, 255)
    note right of User: App Startup & Configuration
    User->>ExpoApp: Launch app
    ExpoApp->>Config: Import backend.js
    Config-->>APIService: Backend URL (10.0.2.2:8000)
    APIService->>APIService: Detect environment<br/>Android emulator?<br/>Physical device?<br/>Web?
    APIService-->>ExpoApp: BaseURL configured
    end

    rect rgb(150, 200, 255)
    note right of User: Search for Recipe
    User->>ExpoApp: Enter "pasta"
    ExpoApp->>APIService: searchRecipes()
    APIService->>Django: HTTP request<br/>to backend
    Django->>Django: Query TheMealDB<br/>Cache results
    Django-->>APIService: JSON response
    APIService-->>ExpoApp: Parsed recipes
    ExpoApp-->>User: Display search results
    end

    rect rgb(150, 255, 200)
    note right of User: View Recipe Details
    User->>ExpoApp: Tap recipe card
    ExpoApp->>APIService: getRecipeDetails(meal_id)
    APIService->>Django: GET /recipes/meal/<meal_id>/
    Django->>Django: Fetch from cache<br/>or API
    Django-->>APIService: Recipe details JSON
    APIService-->>ExpoApp: Parsed recipe
    ExpoApp-->>User: Display full recipe page
    end

    rect rgb(255, 200, 150)
    note right of User: Health Check
    ExpoApp->>APIService: Health check
    APIService->>Django: GET /api/ping/
    Django-->>APIService: {"status": "ok"}
    APIService-->>ExpoApp: Backend reachable
    end
```
