# Hungry Ho - Application Algorithms

## 1. Recipe Discovery Algorithm

### 1.1 Dashboard Recipe Loading

```
ALGORITHM: LoadDashboardRecipes()
INPUT: User request, search_query (optional)
OUTPUT: List of recipes to display

BEGIN
    IF search_query is provided THEN
        recipes = SearchRecipesFromAPI(search_query)
    ELSE
        recipes = []
        FOR i = 1 TO 3 DO
            random_meal = FetchRandomMealFromAPI()
            recipes.ADD(random_meal)
        END FOR
    END IF
    
    FOR EACH recipe IN recipes DO
        recipe.image = recipe.strMealThumb
        recipe.name = recipe.strMeal
        recipe.category = recipe.strCategory
    END FOR
    
    RETURN recipes
END
```

### 1.2 Recipe Search (local dataset)

```
ALGORITHM: SearchRecipesFromAPI(search_query)
INPUT: search_query (string)
OUTPUT: List of meals matching query

BEGIN
    cache_key = "meals_" + search_query
    
    // Check cache first
    cached_meals = CACHE.GET(cache_key)
    IF cached_meals IS NOT NULL THEN
        RETURN cached_meals
    END IF
    
    // Fetch from API
    # the server now searches the local file `data/local_recipes.json` for matching `strMeal` or `strTags`
    response = HTTP.GET(url, timeout=5)
    
    IF response.status_code == 200 THEN
        data = JSON.PARSE(response.body)
        meals = data.meals OR []
        
        // Cache for 1 hour
        CACHE.SET(cache_key, meals, TTL=3600)
        RETURN meals
    ELSE
        LOG_ERROR("API request failed")
        RETURN []
    END IF
END
```

## 2. Recipe Detail Retrieval Algorithm

### 2.1 Fetch Full Recipe Details

```
ALGORITHM: GetMealDetails(meal_id)
INPUT: meal_id (string)
OUTPUT: Complete meal object with ingredients

BEGIN
    cache_key = "meal_detail_" + meal_id
    
    // Check cache
    cached_meal = CACHE.GET(cache_key)
    IF cached_meal IS NOT NULL THEN
        RETURN cached_meal
    END IF
    
    // Fetch from API
    # the server looks up `idMeal` in `data/local_recipes.json` and returns the recipe object
    response = HTTP.GET(url, timeout=5)
    
    IF response.status_code == 200 AND response.meals IS NOT EMPTY THEN
        meal = response.meals[0]
        
        // Parse ingredients and measures
        ingredients = []
        FOR i = 1 TO 20 DO
            ingredient = meal.GET("strIngredient" + i, "").STRIP()
            measure = meal.GET("strMeasure" + i, "").STRIP()
            
            IF ingredient IS NOT EMPTY THEN
                ingredients.ADD({
                    name: ingredient,
                    measure: measure
                })
            END IF
        END FOR
        
        meal.ingredients = ingredients
        
        // Parse instructions into steps
        instructions_text = meal.strInstructions
        instructions_list = instructions_text.SPLIT(".")
        instructions_list = [step.STRIP() FOR step IN instructions_list IF step.STRIP().LENGTH > 5]
        meal.instructions_list = instructions_list
        
        // Cache for 1 hour
        CACHE.SET(cache_key, meal, TTL=3600)
        RETURN meal
    ELSE
        RETURN NULL
    END IF
END
```

## 3. User Authentication Algorithm

### 3.1 User Registration

```
ALGORITHM: RegisterUser(username, email, password, password_confirm)
INPUT: username, email, password, password_confirm
OUTPUT: Success/Failure message

BEGIN
    // Validate inputs
    IF password != password_confirm THEN
        RETURN ERROR("Passwords do not match")
    END IF
    
    // Check if username exists
    existing_user = DATABASE.QUERY("SELECT * FROM users WHERE username = ?", username)
    IF existing_user IS NOT NULL THEN
        RETURN ERROR("Username already exists")
    END IF
    
    // Hash password
    hashed_password = HASH_PASSWORD(password)
    
    // Create user record
    user = DATABASE.INSERT("users", {
        username: username,
        email: email,
        password: hashed_password,
        date_joined: NOW()
    })
    
    // Create user profile
    DATABASE.INSERT("user_profiles", {
        user_id: user.id,
        dietary_preferences: [],
        allergies: []
    })
    
    SESSION.CREATE(user.id)
    RETURN SUCCESS("User registered successfully")
END
```

### 3.2 User Login

```
ALGORITHM: LoginUser(username, password)
INPUT: username, password
OUTPUT: Session token or error

BEGIN
    // Query user by username
    user = DATABASE.QUERY("SELECT * FROM users WHERE username = ?", username)
    
    IF user IS NULL THEN
        RETURN ERROR("Invalid username or password")
    END IF
    
    // Verify password
    IF NOT VERIFY_PASSWORD(password, user.password) THEN
        RETURN ERROR("Invalid username or password")
    END IF
    
    // Create session
    session_token = SESSION.CREATE(user.id)
    
    // Set session cookie
    RESPONSE.SET_COOKIE("session_id", session_token, {
        httponly: true,
        secure: true,
        samesite: "Lax",
        max_age: 86400  // 24 hours
    })
    
    RETURN SUCCESS(session_token)
END
```

### 3.3 Check Authentication

```
ALGORITHM: VerifySession(request)
INPUT: HTTP request with session cookie
OUTPUT: user_id or NULL

BEGIN
    session_token = request.GET_COOKIE("session_id")
    
    IF session_token IS NULL THEN
        RETURN NULL
    END IF
    
    // Query session store
    session = SESSION.GET(session_token)
    
    IF session IS NULL OR session.EXPIRED() THEN
        SESSION.DELETE(session_token)
        RETURN NULL
    END IF
    
    // Verify user still exists
    user = DATABASE.QUERY("SELECT * FROM users WHERE id = ?", session.user_id)
    IF user IS NULL THEN
        SESSION.DELETE(session_token)
        RETURN NULL
    END IF
    
    RETURN session.user_id
END
```

## 4. Emotion Tracking Algorithm

### 4.1 Log Emotion

```
ALGORITHM: LogEmotion(user_id, emotion, confidence)
INPUT: user_id, emotion (string), confidence (0-100)
OUTPUT: EmotionLog record

BEGIN
    // Validate inputs
    IF confidence < 0 OR confidence > 100 THEN
        confidence = MAX(0, MIN(100, confidence))
    END IF
    
    // Create emotion log
    emotion_log = DATABASE.INSERT("emotion_logs", {
        user_id: user_id,
        emotion: emotion.LOWER(),
        confidence: confidence,
        timestamp: NOW()
    })
    
    // Get emotion statistics
    emotion_count = DATABASE.COUNT("emotion_logs", 
        WHERE: "user_id = ? AND emotion = ?", 
        params: [user_id, emotion]
    )
    
    RETURN emotion_log
END
```

### 4.2 Get Emotion History

```
ALGORITHM: GetEmotionHistory(user_id, days=7)
INPUT: user_id, days (optional, default=7)
OUTPUT: List of emotion logs

BEGIN
    start_date = NOW() - (days * 24 * 3600)
    
    emotion_logs = DATABASE.QUERY(
        "SELECT * FROM emotion_logs 
         WHERE user_id = ? AND timestamp >= ? 
         ORDER BY timestamp DESC",
        [user_id, start_date]
    )
    
    // Calculate statistics
    stats = {
        total: emotion_logs.COUNT(),
        by_emotion: {},
        average_confidence: 0
    }
    
    total_confidence = 0
    FOR EACH log IN emotion_logs DO
        emotion = log.emotion
        IF emotion NOT IN stats.by_emotion THEN
            stats.by_emotion[emotion] = 0
        END IF
        stats.by_emotion[emotion] += 1
        total_confidence += log.confidence
    END FOR
    
    IF emotion_logs.COUNT() > 0 THEN
        stats.average_confidence = total_confidence / emotion_logs.COUNT()
    END IF
    
    RETURN {logs: emotion_logs, stats: stats}
END
```

## 5. Pantry Management Algorithm

### 5.1 Add Ingredient to Pantry

```
ALGORITHM: AddPantryItem(user_id, ingredient_name, quantity, expiry_date)
INPUT: user_id, ingredient_name, quantity, expiry_date
OUTPUT: PantryItem record

BEGIN
    // Get or create ingredient
    ingredient = DATABASE.QUERY(
        "SELECT * FROM ingredients WHERE name = ?", 
        ingredient_name
    )
    
    IF ingredient IS NULL THEN
        ingredient = DATABASE.INSERT("ingredients", {
            name: ingredient_name,
            nutrition_data: {}
        })
    END IF
    
    // Add to user pantry
    pantry_item = DATABASE.INSERT("user_pantry", {
        user_id: user_id,
        ingredient_id: ingredient.id,
        quantity: quantity,
        expiry: expiry_date,
        added_date: NOW()
    })
    
    RETURN pantry_item
END
```

### 5.2 Check Expired Items

```
ALGORITHM: CheckExpiredItems(user_id)
INPUT: user_id
OUTPUT: List of expired pantry items

BEGIN
    today = NOW().DATE()
    
    expired_items = DATABASE.QUERY(
        "SELECT p.*, i.name 
         FROM user_pantry p 
         JOIN ingredients i ON p.ingredient_id = i.id 
         WHERE p.user_id = ? AND p.expiry < ? AND p.expiry IS NOT NULL",
        [user_id, today]
    )
    
    // Remove expired items
    FOR EACH item IN expired_items DO
        DATABASE.DELETE("user_pantry", WHERE: "id = ?", item.id)
    END FOR
    
    RETURN expired_items
END
```

## 6. Mobile App Backend Connection Algorithm

### 6.1 Runtime Backend Detection

```
ALGORITHM: DetectBackendURL()
INPUT: None (device environment detection)
OUTPUT: Backend base URL (string)

BEGIN
    // Try to get manifest debuggerHost (physical device)
    debuggerHost = MANIFEST.GET_PROPERTY("debuggerHost")
    IF debuggerHost IS NOT NULL THEN
        RETURN "http://" + debuggerHost
    END IF
    
    // Check if running on Android emulator
    IF PLATFORM == "Android" THEN
        RETURN "http://10.0.2.2:8000"  // Android emulator host mapping
    END IF
    
    // Check developer override configuration
    override_url = REQUIRE("./config/backend.js").BASE_URL
    IF override_url IS NOT EMPTY THEN
        RETURN override_url
    END IF
    
    // Default fallback
    RETURN "http://localhost:8000"
END
```

### 6.2 Mobile API Request with Retry Logic

```
ALGORITHM: MobileAPIRequest(endpoint, method, data, retry_count=3)
INPUT: endpoint, HTTP method, request data, retry attempts
OUTPUT: API response or error

BEGIN
    base_url = DetectBackendURL()
    url = base_url + endpoint
    
    retry = 0
    WHILE retry < retry_count DO
        TRY
            IF method == "GET" THEN
                response = HTTP.GET(url, timeout=10)
            ELSE IF method == "POST" THEN
                response = HTTP.POST(url, data=data, timeout=10)
            END IF
            
            IF response.status_code >= 200 AND response.status_code < 300 THEN
                RETURN {success: true, data: JSON.PARSE(response.body)}
            ELSE IF response.status_code >= 500 THEN
                // Server error, retry
                retry += 1
                WAIT(2^retry)  // Exponential backoff
            ELSE
                // Client error, don't retry
                RETURN {success: false, error: response.status_code}
            END IF
        CATCH error THEN
            retry += 1
            IF retry < retry_count THEN
                WAIT(2^retry)
            ELSE
                RETURN {success: false, error: error.message}
            END IF
        END CATCH
    END WHILE
    
    RETURN {success: false, error: "Max retries exceeded"}
END
```

## 7. Caching Strategy Algorithm

### 7.1 Cache-First Strategy

```
ALGORITHM: CacheFirstRequest(cache_key, fetch_function, ttl)
INPUT: cache_key, function to fetch data, time-to-live in seconds
OUTPUT: Data from cache or fresh fetch

BEGIN
    // Check cache
    cached_data = CACHE.GET(cache_key)
    
    IF cached_data IS NOT NULL THEN
        RETURN cached_data
    END IF
    
    TRY
        // Fetch fresh data
        fresh_data = fetch_function()
        
        IF fresh_data IS NOT NULL THEN
            // Store in cache
            CACHE.SET(cache_key, fresh_data, ttl)
            RETURN fresh_data
        END IF
    CATCH error THEN
        LOG_ERROR("Fetch failed: " + error.message)
        RETURN NULL
    END CATCH
END
```

## 8. Nutrition Calculation Algorithm

### 8.1 Calculate Daily Totals

```
ALGORITHM: CalculateDailyNutrition(user_id, date)
INPUT: user_id, target date
OUTPUT: Daily nutrition summary

BEGIN
    // Query meals logged for the day
    meals = DATABASE.QUERY(
        "SELECT r.nutrition FROM recipe_suggestions rs 
         JOIN recipes r ON rs.recipe_id = r.id 
         WHERE rs.user_id = ? AND DATE(rs.created_at) = ?",
        [user_id, date]
    )
    
    totals = {
        calories: 0,
        protein: 0,
        carbs: 0,
        fat: 0,
        meal_count: 0
    }
    
    FOR EACH meal IN meals DO
        nutrition = JSON.PARSE(meal.nutrition)
        totals.calories += nutrition.calories OR 0
        totals.protein += nutrition.protein OR 0
        totals.carbs += nutrition.carbs OR 0
        totals.fat += nutrition.fat OR 0
        totals.meal_count += 1
    END FOR
    
    // Calculate averages
    IF totals.meal_count > 0 THEN
        totals.avg_calories_per_meal = totals.calories / totals.meal_count
    END IF
    
    RETURN totals
END
```

## 9. Rate Limiting Algorithm

```
ALGORITHM: CheckRateLimit(user_id, action, limit, window_seconds)
INPUT: user_id, action type, request limit, time window
OUTPUT: true if allowed, false if rate limited

BEGIN
    key = user_id + ":" + action
    current_time = NOW()
    window_start = current_time - window_seconds
    
    // Count requests in time window
    request_count = CACHE.INCR(key)
    
    IF request_count == 1 THEN
        // First request in window, set expiry
        CACHE.SET_EXPIRY(key, window_seconds)
    END IF
    
    IF request_count > limit THEN
        RETURN false  // Rate limit exceeded
    END IF
    
    RETURN true  // Request allowed
END
```

## 10. Data Validation Algorithm

```
ALGORITHM: ValidateUserInput(input_type, value)
INPUT: input type, value to validate
OUTPUT: true if valid, false otherwise

BEGIN
    SWITCH input_type DO
        CASE "username":
            IF value.LENGTH < 3 OR value.LENGTH > 30 THEN
                RETURN false
            END IF
            IF NOT REGEX_MATCH(value, "^[a-zA-Z0-9_]+$") THEN
                RETURN false
            END IF
            RETURN true
            
        CASE "email":
            IF NOT REGEX_MATCH(value, "^[^@]+@[^@]+\.[^@]+$") THEN
                RETURN false
            END IF
            RETURN true
            
        CASE "password":
            IF value.LENGTH < 6 THEN
                RETURN false
            END IF
            RETURN true
            
        CASE "quantity":
            IF value < 0 OR value > 999999 THEN
                RETURN false
            END IF
            RETURN true
            
        DEFAULT:
            RETURN false
    END SWITCH
END
```

---

## Algorithm Complexity Analysis

| Algorithm | Time Complexity | Space Complexity | Notes |
|-----------|-----------------|------------------|-------|
| SearchRecipesFromAPI | O(1) cache / O(n) API | O(n) | n = number of recipes returned |
| GetMealDetails | O(1) cache / O(1) parsing | O(m) | m = number of ingredients (max 20) |
| LoginUser | O(1) database query | O(1) | Hash verification is constant time |
| LogEmotion | O(1) insert + O(n) count | O(1) | n = emotion log records |
| CheckExpiredItems | O(n) where n = pantry items | O(n) | Linear scan for expired items |
| CalculateDailyNutrition | O(m) where m = meals for day | O(1) | Iterates through logged meals |
| CacheFirstRequest | O(1) cache lookup | O(data_size) | Cache retrieval is constant |

---

## Performance Optimization Strategies

1. **Caching**: TTL-based caching for API results (3600s)
2. **Database Indexing**: Index on user_id, email for faster queries
3. **Lazy Loading**: Load ingredients only when recipe details are viewed
4. **Batch Operations**: Insert multiple pantry items in single transaction
5. **Exponential Backoff**: Retry failed API calls with increasing delays
6. **Rate Limiting**: Prevent abuse by limiting requests per user
7. **Connection Pooling**: Reuse database connections for efficiency
