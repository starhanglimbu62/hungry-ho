# Phase 5: Smart UI & Personalization (Reference: eatthismuch.com)

## Vision

Build a **comprehensive personalization system** that captures user preferences at signup and uses them to generate tailored meal plans. Like EatThisMuch, users get:
- Smart onboarding with health & dietary questions
- Personalized macro targets based on goals
- Recipe recommendations matching preferences
- Budget-aware meal planning
- Dynamic plan generation based on preferences

---

## Part A: Backend API Extensions

### 1. Enhanced User Profile Model
**File:** `users/models.py`

Add fields to capture user personalization:

```python
class User(AbstractUser):
    # ... existing fields ...
    
    # Physical metrics
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height_cm = models.IntegerField(null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    
    # Goals
    GOAL_CHOICES = [
        ('lose_weight', 'Lose Weight'),
        ('maintain', 'Maintain Weight'),
        ('gain_weight', 'Gain Weight'),
        ('muscle', 'Build Muscle'),
        ('general_health', 'General Health'),
    ]
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, blank=True)
    
    # Dietary preferences
    DIET_CHOICES = [
        ('omnivore', 'Omnivore (No Restrictions)'),
        ('vegetarian', 'Vegetarian'),
        ('vegan', 'Vegan'),
        ('pescatarian', 'Pescatarian'),
        ('hindu', 'Hindu (No Beef)'),
        ('muslim', 'Muslim (Halal)'),
        ('keto', 'Keto'),
        ('paleo', 'Paleo'),
        ('gluten_free', 'Gluten Free'),
        ('dairy_free', 'Dairy Free'),
    ]
    diet_type = models.CharField(max_length=50, choices=DIET_CHOICES, blank=True)
    
    # Allergies & restrictions
    allergies = models.JSONField(default=list, blank=True)  # ['peanuts', 'shellfish', ...]
    disliked_ingredients = models.JSONField(default=list, blank=True)
    
    # Cuisine preferences
    preferred_cuisines = models.JSONField(default=list, blank=True)  # ['nepali', 'indian', 'italian']
    
    # Budget
    BUDGET_CHOICES = [
        ('low', 'Low (Budget-friendly)'),
        ('medium', 'Medium'),
        ('high', 'High (Premium ingredients)'),
    ]
    budget_level = models.CharField(max_length=20, choices=BUDGET_CHOICES, default='medium')
    monthly_food_budget = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Activity level
    ACTIVITY_CHOICES = [
        ('sedentary', 'Sedentary (Little or no exercise)'),
        ('light', 'Light (1-3 days/week)'),
        ('moderate', 'Moderate (3-5 days/week)'),
        ('active', 'Active (6-7 days/week)'),
        ('very_active', 'Very Active (Sports/Labor)'),
    ]
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_CHOICES, blank=True)
    
    # Cooking preferences
    COOKING_SKILL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced Chef'),
    ]
    cooking_skill = models.CharField(max_length=20, choices=COOKING_SKILL_CHOICES, default='intermediate')
    
    # Daily meal preferences
    meals_per_day = models.IntegerField(default=3)  # 2, 3, 4, 5, etc.
    
    # Macro targets (auto-calculated based on metrics + goals)
    daily_calorie_target = models.IntegerField(default=2000)
    daily_protein_g = models.IntegerField(default=150)
    daily_carbs_g = models.IntegerField(default=200)
    daily_fat_g = models.IntegerField(default=65)
    
    # Preferences setup
    is_setup_complete = models.BooleanField(default=False)
    preferences_updated_at = models.DateTimeField(null=True, blank=True)
```

### 2. Macro Calculator Service
**File:** `nutrition/services/macro_calculator.py`

```python
class MacroCalculator:
    """Calculate daily macro targets based on user profile."""
    
    @staticmethod
    def calculate_tdee(weight_kg, height_cm, age, gender, activity_level):
        """Calculate Total Daily Energy Expenditure using Mifflin-St Jeor equation."""
        # BMR calculation
        if gender == 'male':
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
        else:
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
        
        # Activity multipliers
        activity_multipliers = {
            'sedentary': 1.2,
            'light': 1.375,
            'moderate': 1.55,
            'active': 1.725,
            'very_active': 1.9,
        }
        
        tdee = bmr * activity_multipliers.get(activity_level, 1.55)
        return tdee
    
    @staticmethod
    def get_macro_split(tdee, goal):
        """Get macro percentages and grams based on goal."""
        goals = {
            'lose_weight': {'calories_adjust': -500, 'protein': 0.30, 'carbs': 0.40, 'fat': 0.30},
            'maintain': {'calories_adjust': 0, 'protein': 0.25, 'carbs': 0.45, 'fat': 0.30},
            'gain_weight': {'calories_adjust': 500, 'protein': 0.30, 'carbs': 0.50, 'fat': 0.20},
            'muscle': {'calories_adjust': 300, 'protein': 0.35, 'carbs': 0.45, 'fat': 0.20},
            'general_health': {'calories_adjust': 0, 'protein': 0.25, 'carbs': 0.50, 'fat': 0.25},
        }
        
        split = goals.get(goal, goals['general_health'])
        adjusted_tdee = tdee + split['calories_adjust']
        
        return {
            'daily_calories': int(adjusted_tdee),
            'protein_g': int(adjusted_tdee * split['protein'] / 4),
            'carbs_g': int(adjusted_tdee * split['carbs'] / 4),
            'fat_g': int(adjusted_tdee * split['fat'] / 9),
        }
```

### 3. Recipe Filtering by Preferences
**File:** `recipes/services.py` (extend existing)

```python
class RecipeFilter:
    """Filter recipes based on user preferences."""
    
    @staticmethod
    def filter_by_preferences(user):
        """Get recipes matching user's dietary + taste preferences."""
        qs = Recipe.objects.all()
        
        # Filter by diet type
        if user.diet_type == 'vegetarian':
            qs = qs.exclude(recipe_type__in=['meat', 'chicken', 'fish'])
        elif user.diet_type == 'vegan':
            qs = qs.exclude(recipe_type__in=['meat', 'chicken', 'fish', 'dairy', 'eggs'])
        elif user.diet_type == 'hindu':
            qs = qs.exclude(recipe_type='beef')
        
        # Filter by disliked ingredients
        if user.disliked_ingredients:
            for ingredient in user.disliked_ingredients:
                qs = qs.exclude(ingredients__ingredient__name_english=ingredient)
        
        # Filter by preferred cuisines
        if user.preferred_cuisines:
            qs = qs.filter(cuisine_region__in=user.preferred_cuisines)
        
        # Filter by difficulty based on cooking skill
        difficulty_map = {
            'beginner': ['easy'],
            'intermediate': ['easy', 'medium'],
            'advanced': ['easy', 'medium', 'hard'],
        }
        allowed_difficulties = difficulty_map.get(user.cooking_skill, ['easy', 'medium'])
        qs = qs.filter(difficulty_level__in=allowed_difficulties)
        
        return qs
```

### 4. User Profile API Endpoints
**File:** `users/api.py` (new file)

```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from nutrition.services.macro_calculator import MacroCalculator

User = get_user_model()

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'weight_kg', 'height_cm', 'age',
            'goal', 'diet_type', 'allergies', 'disliked_ingredients',
            'preferred_cuisines', 'budget_level', 'activity_level',
            'cooking_skill', 'meals_per_day',
            'daily_calorie_target', 'daily_protein_g', 'daily_carbs_g', 'daily_fat_g',
            'is_setup_complete', 'preferences_updated_at',
        ]

class UserProfileViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    
    def retrieve(self, request):
        """Get user profile."""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    def update(self, request):
        """Update user profile and recalculate macros."""
        user = request.user
        
        # Update fields
        for field in ['weight_kg', 'height_cm', 'age', 'goal', 'diet_type',
                      'activity_level', 'cooking_skill', 'meals_per_day',
                      'budget_level', 'allergies', 'disliked_ingredients',
                      'preferred_cuisines']:
            if field in request.data:
                setattr(user, field, request.data[field])
        
        # Recalculate macros if physical metrics changed
        if all([user.weight_kg, user.height_cm, user.age, user.activity_level]):
            tdee = MacroCalculator.calculate_tdee(
                user.weight_kg, user.height_cm, user.age, 
                'male', user.activity_level
            )
            macros = MacroCalculator.get_macro_split(tdee, user.goal or 'general_health')
            user.daily_calorie_target = macros['daily_calories']
            user.daily_protein_g = macros['protein_g']
            user.daily_carbs_g = macros['carbs_g']
            user.daily_fat_g = macros['fat_g']
        
        user.is_setup_complete = True
        user.preferences_updated_at = timezone.now()
        user.save()
        
        serializer = UserProfileSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def onboard(self, request):
        """Initial onboarding: capture all preferences at once."""
        user = request.user
        
        # Validate required fields
        required = ['weight_kg', 'height_cm', 'age', 'goal', 'diet_type', 'activity_level']
        for field in required:
            if field not in request.data:
                return Response(
                    {'error': f'Missing required field: {field}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Update user via update method
        return self.update(request)
```

### 5. Personalized Meal Plan Generator
**File:** `nutrition/services/personalized_generator.py` (new file)

```python
from recipes.services import RecipeFilter

class PersonalizedMealPlanGenerator:
    """Generate meal plans personalized to user preferences."""
    
    def __init__(self, user):
        self.user = user
        self.recipe_filter = RecipeFilter()
    
    def generate(self, start_date, days=7):
        """Generate personalized meal plan."""
        available_recipes = self.recipe_filter.filter_by_preferences(self.user)
        
        if not available_recipes.exists():
            raise ValueError(f"No recipes available matching {self.user.username}'s preferences")
        
        # Use MealPlanGenerator but with filtered recipes
        from nutrition.services.mealplan_generator import MealPlanGenerator
        
        generator = MealPlanGenerator(user=self.user)
        # Modify to use only available recipes
        result = generator.generate(start_date, days, self.user.meals_per_day, persist=True)
        
        return result
```

---

## Part B: React Frontend

### 1. Onboarding Flow Component Structure

```
src/
├── components/
│   ├── Onboarding/
│   │   ├── OnboardingFlow.tsx (main orchestrator)
│   │   ├── Step1_BasicInfo.tsx (height, weight, age)
│   │   ├── Step2_Goals.tsx (goal selection with results preview)
│   │   ├── Step3_DietaryPrefs.tsx (vegetarian/vegan/etc)
│   │   ├── Step4_Allergies.tsx (allergies + dislikes)
│   │   ├── Step5_Cuisines.tsx (cuisine preferences)
│   │   ├── Step6_Budget.tsx (budget level & monthly budget)
│   │   ├── Step7_Activity.tsx (activity level)
│   │   ├── Step8_CookingSkill.tsx (cooking level + meals/day)
│   │   └── Step9_Summary.tsx (review + generate first plan)
│   ├── Dashboard/
│   │   ├── DashboardLayout.tsx
│   │   ├── MealPlanCard.tsx
│   │   ├── RecipeBrowser.tsx
│   │   └── UserPreferencesPanel.tsx
│   └── MealPlan/
│       ├── MealPlanView.tsx
│       ├── DayCard.tsx
│       ├── MealCard.tsx
│       └── MacroChart.tsx
```

### 2. Onboarding Step Examples

#### Step 1: Basic Health Metrics
```tsx
// src/components/Onboarding/Step1_BasicInfo.tsx
import React, { useState } from 'react';

export const Step1_BasicInfo: React.FC<{onNext: (data) => void}> = ({onNext}) => {
  const [height, setHeight] = useState('');
  const [weight, setWeight] = useState('');
  const [age, setAge] = useState('');
  const [gender, setGender] = useState('male');
  
  return (
    <div className="onboarding-step">
      <h2>Let's Start with Your Body Metrics</h2>
      <p>This helps us calculate your daily calorie needs</p>
      
      <div className="form-group">
        <label>Height (cm)</label>
        <input type="number" value={height} onChange={(e) => setHeight(e.target.value)} />
      </div>
      
      <div className="form-group">
        <label>Weight (kg)</label>
        <input type="number" value={weight} onChange={(e) => setWeight(e.target.value)} />
      </div>
      
      <div className="form-group">
        <label>Age</label>
        <input type="number" value={age} onChange={(e) => setAge(e.target.value)} />
      </div>
      
      <div className="form-group">
        <label>Gender</label>
        <select value={gender} onChange={(e) => setGender(e.target.value)}>
          <option value="male">Male</option>
          <option value="female">Female</option>
        </select>
      </div>
      
      <button onClick={() => onNext({height, weight, age, gender})}>Next</button>
    </div>
  );
};
```

#### Step 2: Goals with Macro Preview
```tsx
// src/components/Onboarding/Step2_Goals.tsx
export const Step2_Goals: React.FC = ({onNext, userMetrics}) => {
  const [goal, setGoal] = useState('general_health');
  
  const goals = [
    {
      id: 'lose_weight',
      label: 'Lose Weight 📉',
      description: 'Reduce calorie intake by 500 cal/day',
      preview: 'Fewer calories, high protein to preserve muscle'
    },
    {
      id: 'maintain',
      label: 'Maintain Weight ⚖️',
      description: 'Keep weight stable',
      preview: 'Balanced macros, normal calories'
    },
    {
      id: 'gain_weight',
      label: 'Gain Weight 📈',
      description: 'Add 500 cal/day for gradual gain',
      preview: 'Extra calories, balanced macros'
    },
    {
      id: 'muscle',
      label: 'Build Muscle 💪',
      description: 'High protein, moderate calorie surplus',
      preview: 'Extra calories, 35% protein, moderate carbs'
    },
    {
      id: 'general_health',
      label: 'General Health 🏥',
      description: 'Eat balanced, healthy meals',
      preview: 'Balanced macros, normal calories'
    },
  ];
  
  return (
    <div className="onboarding-step">
      <h2>What's Your Goal?</h2>
      
      <div className="goals-grid">
        {goals.map(g => (
          <div 
            key={g.id}
            className={`goal-card ${goal === g.id ? 'selected' : ''}`}
            onClick={() => setGoal(g.id)}
          >
            <h3>{g.label}</h3>
            <p>{g.description}</p>
            <small>{g.preview}</small>
          </div>
        ))}
      </div>
      
      <button onClick={() => onNext({goal})}>Next</button>
    </div>
  );
};
```

#### Step 3: Dietary Preferences
```tsx
// src/components/Onboarding/Step3_DietaryPrefs.tsx
export const Step3_DietaryPrefs: React.FC = ({onNext}) => {
  const [dietType, setDietType] = useState('omnivore');
  
  const diets = [
    { id: 'omnivore', label: '🍔 Omnivore', emoji: '🍔' },
    { id: 'vegetarian', label: '🥬 Vegetarian', emoji: '🥬' },
    { id: 'vegan', label: '🌱 Vegan', emoji: '🌱' },
    { id: 'pescatarian', label: '🐟 Pescatarian', emoji: '🐟' },
    { id: 'hindu', label: '🙏 Hindu', emoji: '🙏' },
    { id: 'muslim', label: '☪️ Muslim (Halal)', emoji: '☪️' },
    { id: 'keto', label: '⚡ Keto', emoji: '⚡' },
    { id: 'paleo', label: '🦁 Paleo', emoji: '🦁' },
    { id: 'gluten_free', label: '🌾 Gluten Free', emoji: '🌾' },
    { id: 'dairy_free', label: '🥛 Dairy Free', emoji: '🥛' },
  ];
  
  return (
    <div className="onboarding-step">
      <h2>Dietary Preferences</h2>
      <p>Select your primary dietary preference</p>
      
      <div className="diet-grid">
        {diets.map(d => (
          <button
            key={d.id}
            className={`diet-btn ${dietType === d.id ? 'active' : ''}`}
            onClick={() => setDietType(d.id)}
          >
            <span className="emoji">{d.emoji}</span>
            <span>{d.label}</span>
          </button>
        ))}
      </div>
      
      <button onClick={() => onNext({dietType})}>Next</button>
    </div>
  );
};
```

#### Step 4: Allergies & Dislikes
```tsx
// src/components/Onboarding/Step4_Allergies.tsx
export const Step4_Allergies: React.FC = ({onNext}) => {
  const [selected, setSelected] = useState<string[]>([]);
  
  const commonAllergies = [
    'Peanuts', 'Tree Nuts', 'Shellfish', 'Fish', 'Milk', 'Eggs',
    'Soy', 'Wheat', 'Sesame', 'Mustard'
  ];
  
  const toggleAllergy = (allergen: string) => {
    setSelected(prev =>
      prev.includes(allergen)
        ? prev.filter(a => a !== allergen)
        : [...prev, allergen]
    );
  };
  
  return (
    <div className="onboarding-step">
      <h2>Allergies & Restrictions</h2>
      <p>Select any allergies or ingredients you dislike</p>
      
      <div className="allergies-grid">
        {commonAllergies.map(allergen => (
          <button
            key={allergen}
            className={`allergy-tag ${selected.includes(allergen) ? 'selected' : ''}`}
            onClick={() => toggleAllergy(allergen)}
          >
            {allergen}
            {selected.includes(allergen) && ' ✓'}
          </button>
        ))}
      </div>
      
      <button onClick={() => onNext({allergies: selected})}>Next</button>
    </div>
  );
};
```

### 3. Dashboard Layout

```tsx
// src/components/Dashboard/DashboardLayout.tsx
import React from 'react';

export const DashboardLayout: React.FC = () => {
  const [userProfile, setUserProfile] = useState(null);
  const [mealPlans, setMealPlans] = useState([]);
  
  useEffect(() => {
    fetchUserProfile();
    fetchMealPlans();
  }, []);
  
  const fetchUserProfile = async () => {
    const res = await fetch('/api/users/profile/', {
      headers: { 'Authorization': `Token ${localStorage.getItem('token')}` }
    });
    setUserProfile(await res.json());
  };
  
  const fetchMealPlans = async () => {
    const res = await fetch('/api/mealplans/', {
      headers: { 'Authorization': `Token ${localStorage.getItem('token')}` }
    });
    setMealPlans(await res.json());
  };
  
  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <UserPreferencesPanel user={userProfile} onUpdate={fetchUserProfile} />
      </aside>
      
      <main className="main-content">
        <div className="header">
          <h1>Your Meal Plans</h1>
          <button onClick={() => generateNewPlan()}>+ Generate New Plan</button>
        </div>
        
        <div className="meal-plans-grid">
          {mealPlans.map(plan => (
            <MealPlanCard key={plan.id} plan={plan} />
          ))}
        </div>
      </main>
    </div>
  );
};
```

### 4. Meal Plan Visualization

```tsx
// src/components/MealPlan/MealPlanView.tsx
export const MealPlanView: React.FC<{planId: number}> = ({planId}) => {
  const [plan, setPlan] = useState(null);
  
  useEffect(() => {
    fetchPlan();
  }, [planId]);
  
  return (
    <div className="meal-plan-view">
      <div className="macro-summary">
        <div className="macro-chart">
          {/* Pie chart showing macro distribution */}
          <MacroChart 
            calories={plan?.daily_calories}
            protein={plan?.daily_protein}
            carbs={plan?.daily_carbs}
            fat={plan?.daily_fat}
          />
        </div>
        
        <div className="macro-stats">
          <div className="stat">
            <span className="label">Calories</span>
            <span className="value">{plan?.total_calories} cal</span>
          </div>
          <div className="stat">
            <span className="label">Protein</span>
            <span className="value">{plan?.total_protein}g</span>
          </div>
          <div className="stat">
            <span className="label">Carbs</span>
            <span className="value">{plan?.total_carbs}g</span>
          </div>
          <div className="stat">
            <span className="label">Fat</span>
            <span className="value">{plan?.total_fat}g</span>
          </div>
        </div>
      </div>
      
      <div className="days-timeline">
        {plan?.days.map((day, idx) => (
          <DayCard key={idx} day={day} dayNumber={idx + 1} />
        ))}
      </div>
    </div>
  );
};
```

---

## Part C: Database Migrations

### Create Migration
```bash
python manage.py makemigrations users
python manage.py migrate
```

**Migration file updates:**
- Add all new fields to User model
- Create UserPreferences table (optional, for future expansion)
- Add indexes on frequently queried fields

---

## Part D: Integration Points

### 1. Registration Flow
```
Old: Just username/password
New: Username/password → Onboarding (9 steps) → Dashboard
```

### 2. API Endpoints Required
- `POST /api/users/onboard/` — Submit all onboarding data
- `GET /api/users/profile/` — Get user profile
- `PUT /api/users/profile/` — Update preferences
- `POST /api/users/calculate-macros/` — Get macro recommendations
- `POST /api/mealplans/generate-personalized/` — Generate tailored plan

### 3. Frontend Pages
- `/onboarding` — 9-step wizard (for new users)
- `/dashboard` — Main interface
- `/meal-plan/:id` — View specific plan
- `/settings` — Edit preferences
- `/recipes` — Browse recipes (filtered by preferences)

---

## Part E: Implementation Roadmap

### Week 1: Backend
- [ ] Update User model with new fields (migration)
- [ ] Create MacroCalculator service
- [ ] Create RecipeFilter service  
- [ ] Create PersonalizedMealPlanGenerator
- [ ] Create UserProfile API endpoints
- [ ] Write tests for all services

### Week 2: Frontend - Part 1
- [ ] Set up React project (if not done)
- [ ] Build OnboardingFlow component
- [ ] Implement 9 onboarding steps
- [ ] Add form validation
- [ ] Connect to backend API

### Week 3: Frontend - Part 2
- [ ] Build Dashboard layout
- [ ] Create MealPlanView component
- [ ] Add macro visualization
- [ ] Implement recipe browser
- [ ] Add settings/preferences editor

### Week 4: Polish & Integration
- [ ] End-to-end testing
- [ ] Mobile responsiveness
- [ ] Error handling & validation
- [ ] Loading states & animations
- [ ] Documentation

---

## Part F: Features Inspired by EatThisMuch

| Feature | Implementation |
|---------|-----------------|
| Macro Calculation | MacroCalculator service |
| Goal-Based Plans | Goal field + macro split algorithm |
| Dietary Preferences | Diet type filtering |
| Allergies | Exclude recipes with allergens |
| Cuisine Preferences | Filter by cuisine_region |
| Cooking Difficulty | Filter by skill level |
| Budget Tracking | Recipe cost + budget level |
| Personalized Recipes | RecipeFilter service |
| Macro Tracking | Per-meal + per-day aggregation |
| Plan Variety | Recipe tracking to avoid repeats |

---

## Success Criteria

- ✅ User completes onboarding in < 5 minutes
- ✅ Generated plans match user preferences 100%
- ✅ Macro calculations are accurate
- ✅ No recipes with user's allergies appear
- ✅ All recipes respect diet type choice
- ✅ UI is responsive on mobile/tablet
- ✅ Dashboard shows clear meal breakdown
- ✅ Users can adjust preferences anytime

---

## Next: Phase 4 (Parallel Work)

While UI is being built, Phase 4 (Celery) can proceed independently:
- Background generation tasks
- Scheduled plan refresh
- Notification system

Both can be integrated once complete.
