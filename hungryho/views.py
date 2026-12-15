# hungryho/views.py - Main app views
"""Core website views for the Hungry Ho project.

This module serves a thin layer of HTTP views (Django templates) that read
recipes from the on-disk local dataset (``data/local_recipes.json``) and
provide pages such as the homepage and recipe detail view.

Notes for developers:
- Reading the on-disk JSON can be an I/O hotspot for high request rates; to
    mitigate this we cache the parsed `meals` array in Django's cache system for
    a short TTL. The cache layer keeps requests fast while still allowing
    developers to update the JSON on disk during development.
- The view functions aim to be small and template-driven — keep logic out of
    templates and prefer helper functions below.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from emotions.models import EmotionLog
from recipes.models import Recipe, SavedRecipe
from pantry.models import PantryItem, Ingredient
from nutrition.models import MealPlan
from users.models import User, UserProfile
from users.serializers import UserSerializer
from users.utils import send_confirmation_email
from users.api import RecalculateMacrosHelper
import json
from django.core.cache import cache
import logging

LOG = logging.getLogger(__name__)
from django.http import JsonResponse

# ==================== HOME ====================
def get_meals_from_api(search_query: str | None = None):
    """Fetch meals from the local dataset (`data/local_recipes.json`).

    The app supports a local JSON file at `data/local_recipes.json` containing a
    `meals` array (objects should include `idMeal`, `strMeal`, `strInstructions`, etc.).
    When present, the local file is used and avoids any external network calls.
    """
    # prefer local dataset if present; cache parsed contents for a short period
    # to reduce repeated disk reads when traffic is high
    local_path = 'data/local_recipes.json'
    cache_key = 'local_recipes_meals_v1'

    cached = cache.get(cache_key)
    if cached is None:
        try:
            with open(local_path, 'r', encoding='utf-8') as f:
                payload = json.load(f)
                meals = payload.get('meals', [])
            # short TTL is intentional: development updates to the file will be
            # picked up quickly and traffic will still get a small read-time win.
            cache.set(cache_key, meals, timeout=300)
        except FileNotFoundError:
            LOG.debug('Local recipes file not found: %s', local_path)
            meals = []
    else:
        meals = cached
    
    # Apply search filter if query provided
    if search_query:
        # simple case-insensitive substring match on `strMeal` or `strTags`.
        # This is intentionally straightforward so template searches behave as
        # expected — more advanced search (full-text) can be introduced later.
        q = search_query.lower()
        results = [m for m in meals if q in (m.get('strMeal') or '').lower() or q in (m.get('strTags') or '').lower()]
        return results
    
    return meals

def get_meal_details(meal_id: str | int):
    """Return a single recipe dict by id from the local dataset.

    The function first checks the in-memory cache we maintain for the dataset
    (to avoid repeated file reads). It returns ``None`` if no matching meal
    is found.
    """
    # Prefer local dataset if present
    local_path = 'data/local_recipes.json'
    # Attempt to use the cached JSON if available (faster) then fall back to
    # reading the file directly as a last resort.
    cache_key = 'local_recipes_meals_v1'
    meals = cache.get(cache_key)
    if meals is None:
        try:
            with open(local_path, 'r', encoding='utf-8') as f:
                payload = json.load(f)
                meals = payload.get('meals', [])
            cache.set(cache_key, meals, timeout=300)
        except FileNotFoundError:
            LOG.debug('Meal lookup failed: local dataset missing: %s', local_path)
            return None

    for m in meals:
        if m.get('idMeal') == str(meal_id):
            # return a shallow copy for safety (caller may mutate)
            return dict(m)

    # If we get here, meal not found in local dataset — return None
    print(f"Meal id {meal_id} not found in local dataset: {local_path}")
    return None

def index(request):
    """Home/Dashboard page with recipe list"""
    context = {}
    
    # Get search query
    search_query = request.GET.get('search', '').strip()
    
    # Fetch meals from local dataset (prefer). If search_query present, filtered results returned.
    meals = get_meals_from_api(search_query)
    if not search_query and meals:
        # pick up to 3 random meals to display on the dashboard
        import random
        if len(meals) > 3:
            meals = random.sample(meals, 3)
    
    context['meals'] = meals
    context['search_query'] = search_query
    
    if request.user.is_authenticated:
        context['emotions_count'] = EmotionLog.objects.filter(user=request.user).count()
        context['pantry_items'] = PantryItem.objects.filter(user=request.user).count()
        context['meal_plans'] = MealPlan.objects.filter(user=request.user).count()
        context['recent_emotions'] = EmotionLog.objects.filter(user=request.user).order_by('-timestamp')[:5]
        # Ingredient model uses `name_english` / `name_nepali`; prefer English name for display,
        # fall back to Nepali name when English is not available.
        pantry_qs = PantryItem.objects.filter(user=request.user).values(
            'ingredient__name_english', 'ingredient__name_nepali'
        )
        pantry_names = []
        for row in pantry_qs:
            en = row.get('ingredient__name_english')
            ne = row.get('ingredient__name_nepali')
            pantry_names.append(en or ne or '')
        context['pantry_ingredients'] = pantry_names
    else:
        context['emotions_count'] = EmotionLog.objects.count()
        context['recipes_count'] = Recipe.objects.count()
        context['pantry_ingredients'] = []
    
    return render(request, 'app/home.html', context)


def view_meal(request, meal_id):
    """View full recipe details on your website"""
    meal = get_meal_details(meal_id)

    if not meal:
        messages.error(request, 'Recipe not found!')
        return redirect('home')

    # Parse tags from comma-separated string
    if meal.get('strTags'):
        meal['tags_list'] = [tag.strip() for tag in meal['strTags'].split(',') if tag.strip()]
    else:
        meal['tags_list'] = []

    # Parse instructions from period-separated string into steps
    if meal.get('strInstructions'):
        steps = [step.strip() for step in meal['strInstructions'].split('.') if step.strip()]
        meal['instructions_list'] = steps
    else:
        meal['instructions_list'] = []

    context = {'meal': meal}
    return render(request, 'app/view_meal.html', context)

# ==================== AUTHENTICATION ====================
def register(request):
    """User registration"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, 'Passwords do not match!')
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('register')
        
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            # Newly registered users require email confirmation
            user.is_active = False
            user.save()
            UserProfile.objects.create(user=user)
            send_confirmation_email(request, user)
            messages.success(request, 'Account created. Please check your email to confirm your account.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
            return redirect('register')
    
    return render(request, 'app/register.html')


def user_login(request):
    """User login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')
    
    context = {
        'GOOGLE_CLIENT_ID': settings.GOOGLE_CLIENT_ID,
        'FACEBOOK_APP_ID': settings.FACEBOOK_APP_ID,
    }
    return render(request, 'app/login.html', context)


def user_logout(request):
    """User logout"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required(login_url='login')
def profile(request):
    """User profile"""
    user_profile = UserProfile.objects.get(user=request.user)
    
    if request.method == 'POST':
        user_profile.dietary_preferences = request.POST.get('dietary_preferences', '').split(',')
        user_profile.allergies = request.POST.get('allergies', '').split(',')
        user_profile.save()
        
        request.user.email = request.POST.get('email', request.user.email)
        request.user.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    context = {
        'profile': user_profile,
        'user': request.user
    }
    return render(request, 'app/profile.html', context)


# ==================== EMOTIONS ====================
def emotions(request):
    """Emotions page."""
    if request.user.is_authenticated:
        emotion_logs = EmotionLog.objects.filter(user=request.user).order_by('-timestamp')
        context = {
            'emotion_logs': emotion_logs[:20],
            'emotions': emotion_logs[:20],
            'emotions_count': emotion_logs.count(),
            'recent_emotions': emotion_logs[:10],
            'happy_count': emotion_logs.filter(emotion__icontains='happy').count(),
            'sad_count': emotion_logs.filter(emotion__icontains='sad').count(),
            'calm_count': emotion_logs.filter(emotion__icontains='neutral').count() + emotion_logs.filter(emotion__icontains='calm').count(),
        }
    else:
        context = {
            'emotion_logs': [],
            'emotions': [],
            'emotions_count': 0,
            'recent_emotions': [],
            'happy_count': 0,
            'sad_count': 0,
            'calm_count': 0,
        }
    return render(request, 'app/emotions.html', context)


@login_required(login_url='login')
def add_emotion(request):
    """Add manual emotion log (fallback when camera is unavailable)."""
    if request.method == 'POST':
        emotion = (request.POST.get('emotion') or '').strip()
        intensity = request.POST.get('intensity')
        try:
            raw = float(intensity) if intensity is not None and str(intensity).strip() != '' else 5
            confidence = max(0, min(100, int(round(raw * 10)))) if raw <= 10 else max(0, min(100, int(round(raw))))
        except (TypeError, ValueError):
            confidence = 50

        if not emotion:
            messages.error(request, 'Please select an emotion.')
            return redirect('add_emotion')

        EmotionLog.objects.create(
            user=request.user,
            emotion=emotion,
            confidence=confidence,
        )
        messages.success(request, 'Emotion logged successfully!')
        return redirect('emotions')

    return render(request, 'app/add_emotion.html')


@login_required(login_url='login')
def emotion_history(request):
    """Emotion history analytics."""
    emotion_logs = EmotionLog.objects.filter(user=request.user).order_by('-timestamp')

    total = emotion_logs.count()
    happy_count = emotion_logs.filter(emotion__icontains='happy').count()
    sad_count = emotion_logs.filter(emotion__icontains='sad').count()
    calm_count = emotion_logs.filter(emotion__icontains='neutral').count() + emotion_logs.filter(emotion__icontains='calm').count()

    context = {
        'emotion_logs': emotion_logs[:20],
        'stats': {
            'total': total,
            'happy': happy_count,
            'sad': sad_count,
            'calm': calm_count,
        }
    }
    return render(request, 'app/emotion_history.html', context)


@login_required(login_url='login')
def emotion_capture(request):
    """Web-based emotion capture page (uses browser webcam)."""
    return render(request, 'app/emotion_capture.html', {})


# ==================== RECIPES ====================
def recipes(request):
    """Recipes page"""
    recipes_list = Recipe.objects.all()

    # Search functionality
    search_query = request.GET.get('search', '').strip()
    if search_query:
        recipes_list = recipes_list.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(emotion_tags__icontains=search_query)
            | Q(meal_type__icontains=search_query)
            | Q(country__icontains=search_query)
            | Q(region__icontains=search_query)
        )

    context = {
        'recipes': recipes_list,
        'search_query': search_query,
    }
    return render(request, 'app/recipes.html', context)


def view_recipe(request, id):
    """View single recipe"""
    recipe = get_object_or_404(Recipe, id=id)

    context = {'recipe': recipe}

    if request.user.is_authenticated:
        context['is_saved'] = SavedRecipe.objects.filter(user=request.user, recipe=recipe).exists()

        if request.method == 'POST':
            if request.POST.get('save_recipe'):
                SavedRecipe.objects.get_or_create(user=request.user, recipe=recipe)
                messages.success(request, 'Recipe saved to your collection!')
                return redirect('view_recipe', id=id)
            if request.POST.get('unsave_recipe'):
                SavedRecipe.objects.filter(user=request.user, recipe=recipe).delete()
                messages.success(request, 'Recipe removed from your saved collection.')
                return redirect('view_recipe', id=id)
    else:
        context['is_saved'] = False

    return render(request, 'app/view_recipe.html', context)


@login_required(login_url='login')
def add_recipe(request):
    """Add a new recipe using the current Recipe model schema."""
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        instructions = (request.POST.get('instructions') or '').strip()
        if not name:
            messages.error(request, 'Recipe name is required.')
            return render(request, 'app/add_recipe.html', {'form_data': request.POST})

        def _int(value, default=0):
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        recipe = Recipe.objects.create(
            name=name,
            description=(request.POST.get('description') or '').strip(),
            instructions=instructions,
            country=(request.POST.get('country') or '').strip(),
            region=(request.POST.get('region') or '').strip(),
            prep_time=_int(request.POST.get('prep_time'), 0),
            cook_time=_int(request.POST.get('cook_time'), 0),
            total_time=_int(request.POST.get('total_time'), 0),
            difficulty=(request.POST.get('difficulty') or 'medium').strip() or 'medium',
            servings=_int(request.POST.get('servings'), 4),
            spice_level=(request.POST.get('spice_level') or 'medium').strip() or 'medium',
            emotion_tags=(request.POST.get('emotion_tags') or '').strip(),
            meal_type=(request.POST.get('meal_type') or '').strip(),
            is_vegetarian=bool(request.POST.get('is_vegetarian')),
            is_vegan=bool(request.POST.get('is_vegan')),
            is_gluten_free=bool(request.POST.get('is_gluten_free')),
            calories=_int(request.POST.get('calories'), 0),
            protein=_int(request.POST.get('protein'), 0),
            carbs=_int(request.POST.get('carbs'), 0),
            fat=_int(request.POST.get('fat'), 0),
            image_prompt=(request.POST.get('image_prompt') or '').strip(),
        )

        # Optional simple ingredients input: one per line ("name | qty | unit")
        ingredients_raw = (request.POST.get('ingredients') or '').strip()
        if ingredients_raw:
            from recipes.models import RecipeIngredient
            for order, line in enumerate([l.strip() for l in ingredients_raw.splitlines() if l.strip()]):
                parts = [p.strip() for p in line.split('|')]
                ing_name = parts[0] if parts else ''
                if not ing_name:
                    continue
                qty = 1
                unit = ''
                if len(parts) > 1 and parts[1]:
                    try:
                        qty = float(parts[1])
                    except ValueError:
                        qty = 1
                if len(parts) > 2:
                    unit = parts[2]
                RecipeIngredient.objects.create(
                    recipe=recipe,
                    name=ing_name,
                    quantity=qty,
                    unit=unit,
                    original_text=line,
                    order=order,
                )

        messages.success(request, 'Recipe added successfully!')
        return redirect('view_recipe', id=recipe.id)

    return render(request, 'app/add_recipe.html')


def recipe_suggestions(request):
    """Get recipe suggestions based on mood"""
    emotion = request.GET.get('emotion', '')

    recipes_list = Recipe.objects.all()
    if emotion:
        recipes_list = recipes_list.filter(
            Q(emotion_tags__icontains=emotion) | Q(name__icontains=emotion) | Q(description__icontains=emotion)
        )
    else:
        recipes_list = recipes_list[:5]

    context = {
        'recipes': recipes_list,
        'emotion': emotion
    }
    return render(request, 'app/recipe_suggestions.html', context)


@login_required(login_url='login')
def saved_recipes(request):
    """List recipes saved by the current user."""
    saved = (
        SavedRecipe.objects.filter(user=request.user)
        .select_related('recipe')
        .order_by('-created_at')
    )
    context = {
        'saved_recipes': saved,
        'recipes': [s.recipe for s in saved],
    }
    return render(request, 'app/saved_recipes.html', context)


# ==================== PANTRY ====================
def pantry(request):
    """Pantry inventory"""
    if request.user.is_authenticated:
        items = PantryItem.objects.filter(user=request.user)
    else:
        items = PantryItem.objects.all()[:10]
    
    context = {'items': items}
    return render(request, 'app/pantry.html', context)


@login_required(login_url='login')
def add_pantry_item(request):
    """Add item to pantry."""
    if request.method == 'POST':
        ingredient_name = (request.POST.get('ingredient') or '').strip()
        if not ingredient_name:
            messages.error(request, 'Ingredient name is required.')
            return render(request, 'app/add_pantry_item.html', {'form_data': request.POST})

        try:
            quantity = float(request.POST.get('quantity') or 1)
        except (TypeError, ValueError):
            quantity = 1

        unit = (request.POST.get('unit') or 'piece').strip() or 'piece'
        expiry_date = request.POST.get('expiry_date') or None
        location = (request.POST.get('location') or '').strip()
        notes = (request.POST.get('notes') or '').strip()
        category = (request.POST.get('category') or 'other').strip() or 'other'

        ingredient, _ = Ingredient.objects.get_or_create(
            name_english=ingredient_name,
            defaults={'category': category},
        )
        # If ingredient existed but has default category and user provided one, leave as-is to avoid surprises.

        PantryItem.objects.create(
            user=request.user,
            ingredient=ingredient,
            quantity=quantity,
            unit=unit,
            expiry_date=expiry_date,
            location=location,
            notes=notes,
        )
        messages.success(request, f'Added {ingredient_name} to pantry!')
        return redirect('pantry')

    return render(request, 'app/add_pantry_item.html')


@login_required(login_url='login')
def remove_pantry_item(request, id):
    """Remove item from pantry"""
    item = get_object_or_404(PantryItem, id=id, user=request.user)
    ingredient_name = getattr(item.ingredient, 'name', str(item.ingredient))
    item.delete()
    messages.success(request, f'Removed {ingredient_name} from pantry!')
    return redirect('pantry')


def shopping_list(request):
    """Shopping list"""
    if request.user.is_authenticated:
        low_stock = PantryItem.objects.filter(user=request.user, quantity__lt=1)
    else:
        low_stock = PantryItem.objects.filter(quantity__lt=1)
    
    context = {'shopping_list': low_stock}
    return render(request, 'app/shopping_list.html', context)


def api_ping(request):
    """Simple JSON health endpoint for mobile / monitoring checks."""
    return JsonResponse({'status': 'ok', 'timestamp': timezone.now().isoformat()})


# ==================== NUTRITION ====================
def nutrition(request):
    """Nutrition page"""
    context = {}
    if request.user.is_authenticated:
        # Tracking persistence is being refactored; keep page functional with safe defaults.
        context['total_calories'] = 0
        context['meals_tracked'] = 0
        context['tracking_note'] = 'Meal tracking history is being upgraded. You can still plan meals and save recipes.'
    else:
        context['total_calories'] = 0
        context['meals_tracked'] = 0

    return render(request, 'app/nutrition.html', context)


@login_required(login_url='login')
def track_meal(request):
    """Track meal (UI placeholder while tracking model is refactored)."""
    if request.method == 'POST':
        # Accept submission for UX continuity, but do not persist to a broken legacy model.
        messages.info(request, 'Meal tracking is temporarily unavailable while this feature is being upgraded.')
        return redirect('nutrition')

    recipes_list = Recipe.objects.all().order_by('name')[:200]
    context = {'recipes': recipes_list}
    return render(request, 'app/track_meal.html', context)


@login_required(login_url='login')
def meal_plans(request):
    """Meal plans"""
    plans = MealPlan.objects.filter(user=request.user).order_by('-created_at')

    if request.method == 'POST':
        MealPlan.objects.create(
            user=request.user,
            name=(request.POST.get('name') or '').strip(),
            start_date=request.POST.get('start_date') or None,
            end_date=request.POST.get('end_date') or None,
        )
        messages.success(request, 'Meal plan created!')
        return redirect('meal_plans')

    context = {'plans': plans}
    return render(request, 'app/meal_plans.html', context)


def meal_planner(request):
    """Web-based meal planner UI inspired by EatThisMuch features.

    The frontend uses `/api/v1/meal-plans/generate/` to generate plans
    and `/api/v1/meal-plans/export-shopping-csv/` to download shopping lists.
    """
    return render(request, 'app/meal_planner.html', {})


@login_required(login_url='login')
def user_dashboard(request):
    """Display user's pantry ingredients and recipe suggestions based on pantry names."""
    pantry_items = PantryItem.objects.filter(user=request.user, is_available=True).select_related('ingredient')
    pantry_ingredients = [item.ingredient for item in pantry_items]

    # Match recipes by ingredient name overlap (RecipeIngredient stores names as text).
    pantry_names = []
    for item in pantry_items:
        name = (item.ingredient.name_english or item.ingredient.name_nepali or '').strip().lower()
        if name:
            pantry_names.append(name)

    recipes = Recipe.objects.none()
    if pantry_names:
        q = Q()
        for name in pantry_names:
            q |= Q(ingredients__name__icontains=name)
        recipes = Recipe.objects.filter(q).distinct()[:20]

    context = {
        'pantry_ingredients': pantry_ingredients,
        'recipes': recipes,
    }
    return render(request, 'app/user_dashboard.html', context)


@login_required(login_url='login')
def onboard(request):
    """Web onboarding view: multi-step form for user preferences.
    
    Steps:
    1. Gender & Age
    2. Height & Weight
    3. Activity Level
    4. Primary Goal
    5. Diet Type
    6. Allergies
    7. Favorite Foods
    """
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        try:
            # Step 1: Gender & Age
            if request.POST.get('gender'):
                request.user.gender = request.POST.get('gender')
            if request.POST.get('age'):
                request.user.age = int(request.POST.get('age'))
            
            # Step 2: Height & Weight
            if request.POST.get('height_cm'):
                request.user.height_cm = request.POST.get('height_cm')
            if request.POST.get('current_weight_kg'):
                request.user.current_weight_kg = request.POST.get('current_weight_kg')
            
            # Step 3: Activity Level
            if request.POST.get('activity_level'):
                request.user.activity_level = request.POST.get('activity_level')
            
            # Step 4: Primary Goal
            if request.POST.get('primary_goal'):
                request.user.primary_goal = request.POST.get('primary_goal')
            
            # Step 5: Diet Type
            if request.POST.get('diet_type'):
                request.user.diet_type = request.POST.get('diet_type')
            
            # Step 6: Allergies (comma-separated)
            allergies_input = request.POST.get('allergies', '').strip()
            if allergies_input:
                allergy_list = [a.strip() for a in allergies_input.split(',') if a.strip()]
                request.user.allergies = allergy_list
            
            # Step 7: Favorite Foods (comma-separated)
            favorite_input = request.POST.get('favorite_foods', '').strip()
            if favorite_input:
                favorite_list = [f.strip() for f in favorite_input.split(',') if f.strip()]
                request.user.favorite_foods = favorite_list

            # Recalculate macros based on metrics
            RecalculateMacrosHelper(request.user).execute()
            
            # Mark setup as complete
            request.user.is_setup_complete = True
            request.user.preferences_updated_at = timezone.now()
            request.user.save()

            # Save profile
            user_profile.save()

            messages.success(request, '🎉 Onboarding complete! Your personalized plan is ready.')
            return redirect('home')
        
        except Exception as e:
            LOG.error(f'Onboarding error for user {request.user.id}: {str(e)}')
            messages.error(request, f'Error during onboarding: {str(e)}')
            return redirect('onboard')

    context = {
        'profile': user_profile,
        'user': request.user,
        'activity_levels': [
            ('sedentary', '😴 Sedentary'),
            ('light', '🚶 Light'),
            ('moderate', '🏃 Moderate'),
            ('active', '💪 Active'),
            ('very_active', '⚡ Very Active'),
        ],
        'goals': [
            ('lose_weight', '⬇️ Lose Weight'),
            ('gain_muscle', '💪 Gain Muscle'),
            ('maintain', '⚖️ Maintain'),
            ('improve_health', '❤️ Improve Health'),
        ],
        'diet_types': [
            ('omnivore', '🍽️ Omnivore'),
            ('vegetarian', '🥬 Vegetarian'),
            ('vegan', '🌱 Vegan'),
            ('pescatarian', '🐟 Pescatarian'),
            ('keto', '🥑 Keto'),
            ('gluten_free', '🚫 Gluten Free'),
        ],
    }
    return render(request, 'app/onboard.html', context)
