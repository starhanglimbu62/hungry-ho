# Class Diagram - Hungry Ho

```mermaid
classDiagram
    class User {
        int id
        string username
        string email
        string password
        datetime date_joined
        create_user()
        authenticate()
    }

    class UserProfile {
        int id
        User user
        list dietary_preferences
        list allergies
        string bio
        update_preferences()
    }

    class Recipe {
        int id
        string name
        string mood_category
        int calories
        text instructions
        string image_url
        json nutrition
        datetime created_at
        get_nutrition_info()
    }

    class RecipeSuggestion {
        int id
        User user
        Recipe recipe
        datetime created_at
        save_recipe()
    }

    class EmotionLog {
        int id
        User user
        string emotion
        int confidence
        datetime timestamp
        log_emotion()
        get_history()
    }

    class MealPlan {
        int id
        User user
        date date
        text notes
        datetime created_at
        create_plan()
        update_plan()
    }

    class Ingredient {
        int id
        string name
        json nutrition_data
        get_nutrition()
    }

    class UserPantry {
        int id
        User user
        Ingredient ingredient
        float quantity
        date expiry
        add_item()
        remove_item()
        check_expiry()
    }

    class Nutrition {
        int id
        User user
        date date
        float calories_consumed
        float protein
        float carbs
        float fat
        track_nutrition()
        calculate_daily_totals()
    }

    class Meal {
        string idMeal
        string strMeal
        string strMealThumb
        string strCategory
        string strArea
        text strInstructions
        string strTags
        string strYoutube
        string strSource
        list ingredients
        get_details()
        parse_ingredients()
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
