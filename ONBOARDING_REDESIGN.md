# Onboarding Redesign - EatThisMuch Style

## Overview

The onboarding flow has been completely redesigned to match the style of popular nutrition apps like eatthismuch.com. This provides a modern, user-friendly progressive experience for new users.

## Key Features

### 🎯 7-Step Progressive Disclosure

Users no longer see all fields at once. Instead, they progress through a carefully designed journey:

1. **Step 1: Gender & Age** - Basic demographics with emoji chips (👨 Male, 👩 Female, 🙂 Other)
2. **Step 2: Height & Weight** - Body metrics for calorie calculations
3. **Step 3: Activity Level** - Exercise frequency (😴 Sedentary → ⚡ Very Active)
4. **Step 4: Primary Goal** - Health objectives (⬇️ Lose Weight, 💪 Gain Muscle, ⚖️ Maintain, ❤️ Improve Health)
5. **Step 5: Diet Type** - Dietary restrictions (🍽️ Omnivore, 🥬 Vegetarian, 🌱 Vegan, 🐟 Pescatarian, 🥑 Keto, 🚫 Gluten Free)
6. **Step 6: Allergies** - Food allergies with emoji chips + custom textarea
7. **Step 7: Favorite Foods** - Preferred foods to include in meal plans + custom textarea

### ✨ User Experience Improvements

- **Progress Bar** - Visual indicator showing completion percentage (0-100%)
- **Step Badges** - Numbered badges that show checkmark (✓) when completed
- **Emoji Labels** - Visual, friendly indicators for each option
- **Smooth Animations** - Fade-in transitions between steps
- **Multi-Select Support** - Toggle chips for allergies and favorite foods
- **Free-Text Input** - Textarea for custom entries beyond predefined options
- **Validation** - Client-side validation prevents advancing without required data
- **Mobile Responsive** - Works seamlessly on all screen sizes

### 🔧 Technical Implementation

#### Database Changes
- Added `favorite_foods` field to User model (JSONField)
- Migration created: `users/migrations/0002_add_favorite_foods_field.py`

#### Backend Updates
- Updated `hungryho/views.py` onboard() function to handle new form structure
- Updated serializers to include `favorite_foods` field
- Improved error handling and logging

#### Frontend
- Redesigned `templates/app/onboard.html` (~480 lines)
- Vanilla JavaScript (no new dependencies)
- Tailwind CSS styling
- ~150 lines of CSS animations and styling
- ~200 lines of JavaScript for step navigation and validation

### 📋 Form Data Structure

The form now properly handles:

**Single-Select Fields** (radio-like behavior):
- gender, age
- activity_level
- primary_goal
- diet_type
- height_cm, current_weight_kg

**Multi-Select Fields** (checkbox-like behavior with textarea):
- allergies (predefined chips + custom textarea)
- favorite_foods (predefined chips + custom textarea)

### 🧪 Testing

Comprehensive test suite added (`users/tests.py`):

```python
class OnboardingFlowTest(TestCase):
    - test_onboarding_page_loads() ✅
    - test_onboarding_form_submission() ✅
    - test_favorite_foods_field_exists() ✅
    - test_allergies_field() ✅
```

**All 4 tests passing** - Verified form submission, field persistence, and data types.

## Form Submission Flow

```
User fills Step 1 (gender, age)
    ↓ (Click Next → Validation)
User fills Step 2 (height, weight)
    ↓ (Click Next → Validation)
User fills Steps 3-7
    ↓ (Click "Complete Onboarding" → Final Validation)
JavaScript combines selected chips with textarea values
    ↓ (Form submission)
POST /onboard/ with all form data
    ↓
Django onboard() view processes fields
    ↓
RecalculateMacrosHelper computes calorie/macro targets
    ↓
Sets is_setup_complete = True
    ↓
Redirect to home (dashboard)
```

## API Integration

### UserProfileSerializer Updated

Added `favorite_foods` to serialized fields:

```python
'allergies', 'disliked_ingredients', 'favorite_foods', 'preferred_cuisine_regions'
```

### OnboardingSerializer Updated

Added `favorite_foods` field to accept list of strings:

```python
favorite_foods = serializers.ListField(
    child=serializers.CharField(),
    required=False,
    default=list
)
```

## Data Format

All multi-select fields are stored as comma-separated strings when submitted:

**Example POST Data:**
```
allergies: "peanuts,shellfish,custom allergy"
favorite_foods: "chicken,rice,pasta,custom food"
```

**Backend Processing:**
```python
allergy_list = [a.strip() for a in allergies_input.split(',') if a.strip()]
# Result: ['peanuts', 'shellfish', 'custom allergy']
```

**Database Storage (JSONField):**
```json
{
  "allergies": ["peanuts", "shellfish", "custom allergy"],
  "favorite_foods": ["chicken", "rice", "pasta", "custom food"]
}
```

## Files Modified

1. **templates/app/onboard.html** - Complete template redesign
2. **hungryho/views.py** - Updated onboard() view function
3. **users/models.py** - Added favorite_foods field
4. **users/api.py** - Updated serializers
5. **users/migrations/0002_add_favorite_foods_field.py** - New migration
6. **users/tests.py** - Added comprehensive test suite

## Migration Steps

If upgrading existing deployment:

```bash
# Create and apply migration
python manage.py makemigrations users
python manage.py migrate users

# Clear any cached templates
python manage.py collectstatic --noinput
```

## User Flow During Onboarding

1. User registers/logs in
2. Redirected to `/onboard/`
3. Sees Step 1 with progress bar (1 of 7 steps)
4. Selects gender, enters age → Clicks "Next"
5. Proceeds through steps 2-7
6. Final step shows "Complete Onboarding" button
7. Form submission validates all required fields
8. Backend saves all data, calculates macros
9. Redirected to home/dashboard

## Customization Options

To modify the onboarding flow:

1. **Add/remove steps**: Edit `totalSteps` constant and add/remove `.step-container` divs
2. **Change emoji labels**: Edit chip buttons' content (emoji and text)
3. **Modify styling**: Update CSS in `<style>` block
4. **Add validation rules**: Update `validateStep()` function
5. **Customize options**: Edit chip data-values and backend choices

## Browser Compatibility

- Modern browsers (Chrome, Firefox, Safari, Edge)
- Mobile browsers (iOS Safari, Chrome Android)
- No JavaScript transpilation needed (ES6)
- Progressive enhancement (form works without JavaScript)

## Performance

- **Template size**: ~480 lines (reasonable for single-page view)
- **CSS**: ~150 lines (minimal, all inline)
- **JavaScript**: ~200 lines (vanilla, no frameworks)
- **Dependencies**: No new packages required
- **Load time**: Instant (all inline, no external requests)

## Future Enhancements

Potential improvements for future iterations:

1. Add progress persistence (save to localStorage)
2. Skip non-critical steps option
3. Integration with recipe generation
4. Dietary restriction detection from allergies
5. Suggested meals based on preferences
6. Macro target customization UI
7. Cooking skill level questions
8. Budget preferences
9. Cuisine preference selection

## Support

For issues or questions:
- Check test cases in `users/tests.py`
- Review form submission in browser DevTools
- Verify database migration applied: `python manage.py migrate --list`
- Check Django logs for backend errors
