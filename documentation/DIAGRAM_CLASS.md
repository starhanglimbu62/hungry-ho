# Class Diagram - Hungry Ho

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
