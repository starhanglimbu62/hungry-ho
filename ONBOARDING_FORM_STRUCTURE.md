# Onboarding Form Structure

## 7-Step Progressive Journey

```
START
  │
  ├─→ STEP 1: "Let's start with the basics"
  │   ├─ Gender: [👨 Male] [👩 Female] [🙂 Other]
  │   └─ Age: [____] years
  │       └─ VALIDATION: Gender & Age required
  │
  ├─→ STEP 2: "Your measurements"
  │   ├─ Height: [____] cm
  │   └─ Weight: [____] kg
  │       └─ VALIDATION: Height & Weight required
  │
  ├─→ STEP 3: "How active are you?"
  │   ├─ [😴 Sedentary]
  │   ├─ [🚶 Light (1-3 days/week)]
  │   ├─ [🏃 Moderate (3-5 days/week)]
  │   ├─ [💪 Active (6-7 days/week)]
  │   └─ [⚡ Very Active (intense training)]
  │       └─ VALIDATION: Activity level required
  │
  ├─→ STEP 4: "What's your main goal?"
  │   ├─ [⬇️ Lose Weight]
  │   ├─ [💪 Gain Muscle]
  │   ├─ [⚖️ Maintain]
  │   └─ [❤️ Improve Health]
  │       └─ VALIDATION: Goal required
  │
  ├─→ STEP 5: "Dietary preferences"
  │   ├─ [🍽️ Omnivore]
  │   ├─ [🥬 Vegetarian]
  │   ├─ [🌱 Vegan]
  │   ├─ [🐟 Pescatarian]
  │   ├─ [🥑 Keto]
  │   └─ [🚫 Gluten Free]
  │       └─ VALIDATION: Diet type required
  │
  ├─→ STEP 6: "Food allergies"
  │   ├─ [🥜 Peanuts]
  │   ├─ [🌳 Tree Nuts]
  │   ├─ [🦞 Shellfish]
  │   ├─ [🥛 Milk]
  │   ├─ [🥚 Eggs]
  │   ├─ [🫘 Soy]
  │   ├─ [🌾 Wheat]
  │   ├─ [🐠 Fish]
  │   └─ Custom textarea: [add other allergies...]
  │       └─ VALIDATION: None (optional)
  │
  ├─→ STEP 7: "Your favorite foods"
  │   ├─ [🍗 Chicken]
  │   ├─ [🐟 Fish]
  │   ├─ [🥩 Beef]
  │   ├─ [🍚 Rice]
  │   ├─ [🍝 Pasta]
  │   ├─ [🥦 Vegetables]
  │   ├─ [🍎 Fruits]
  │   ├─ [🧀 Dairy]
  │   ├─ [🌶️ Spicy Food]
  │   ├─ [🍰 Desserts]
  │   └─ Custom textarea: [add other favorites...]
  │       └─ VALIDATION: None (optional)
  │
  └─→ SUBMIT
      │
      └─ Backend Processing
          ├─ Save all fields to User model
          ├─ Convert comma-separated values to JSON arrays
          ├─ Calculate daily calorie targets
          ├─ Calculate macro targets (protein, carbs, fat)
          ├─ Set is_setup_complete = True
          └─ Redirect to home/dashboard
```

## Progress Bar Visualization

```
Step 1: |████░░░░░░░░░░░░░░░░| 14%
Step 2: |████████░░░░░░░░░░░░| 29%
Step 3: |████████████░░░░░░░░| 43%
Step 4: |████████████████░░░░| 57%
Step 5: |████████████████████░| 71%
Step 6: |████████████████████████░| 86%
Step 7: |████████████████████████████| 100%
```

## Step Badges

```
Completed steps:        Current step:          Future steps:
✓ (green checkmark)     2 (step number)        3 (gray number)
✓ (green checkmark)     ↓                      4 (gray number)
                        Current section        5 (gray number)
                        highlighted            ...
```

## Form Navigation

```
┌─────────────────────────────────┐
│ Step 1                          │
├─────────────────────────────────┤
│ [← Previous] [Next →]           │  (Step 1: Previous hidden)
└─────────────────────────────────┘

┌─────────────────────────────────┐
│ Step 2-6                        │
├─────────────────────────────────┤
│ [← Previous] [Next →]           │  (Both buttons visible)
└─────────────────────────────────┘

┌─────────────────────────────────┐
│ Step 7                          │
├─────────────────────────────────┤
│ [← Previous] [Complete Onboarding] │  (Next hidden, Submit shown)
└─────────────────────────────────┘
```

## Chip Interaction Types

### Single-Select (Radio-like)
```
Gender Selection:
[👨 Male  ] [👩 Female] [🙂 Other ]
     ↓ click
[👨 Male  ] [👩 Female] [🙂 Other ]  ← Selected
     (only one can be selected at a time)

When clicked again:
- Deselects all chips in the group
- Selects the clicked chip
- Updates hidden input field with selected value
```

### Multi-Select (Checkbox-like)
```
Allergies:
[🥜 Peanuts] [🌳 Tree Nuts] [🦞 Shellfish] ...
     ↓ click
[🥜 Peanuts] [🌳 Tree Nuts] [🦞 Shellfish]
(multiple can be selected)

Custom input textarea:
[Additional allergies or notes...]

When form submits:
1. Gather all selected chips
2. Combine with textarea content
3. Join with commas
4. Send as: "peanuts,tree nuts,custom allergy"
```

## Data Transformation on Submit

```
HTML Form Data:
{
  "gender": "male",
  "age": "28",
  "height_cm": "175.5",
  "current_weight_kg": "75.0",
  "activity_level": "moderate",
  "primary_goal": "maintain",
  "diet_type": "omnivore",
  "allergies": "peanuts,shellfish,dairy",
  "favorite_foods": "chicken,rice,pasta,vegetables"
}

JavaScript Processing:
// Combine chip selections with textarea values
const allergyChips = ['peanuts', 'shellfish'];
const allergyText = 'dairy';
allergies = [...allergyChips, allergyText].join(',');

const foodChips = ['chicken', 'rice'];
const foodText = 'pasta,vegetables';
favorite_foods = [...foodChips, ...foodText.split(',')].join(',');

Backend Processing:
# Split comma-separated strings
allergy_list = ['peanuts', 'shellfish', 'dairy']
food_list = ['chicken', 'rice', 'pasta', 'vegetables']

# Store in JSONField
user.allergies = allergy_list  # Stored as JSON array
user.favorite_foods = food_list  # Stored as JSON array

Database Storage:
{
  "allergies": ["peanuts", "shellfish", "dairy"],
  "favorite_foods": ["chicken", "rice", "pasta", "vegetables"]
}
```

## Visual Design

### Color Scheme
- Primary Green: `#16a34a` (buttons, progress bar, selected chips)
- Light Green: `#f0fdf4` (unselected chip background)
- Gray: `#e5e7eb` (progress bar, disabled states)
- Text Dark: `#1f2937` (headings)
- Text Light: `#6b7280` (descriptions)
- White: `#ffffff` (form background)

### Animations
```
Step Transition:
From: opacity 0, translateY(10px)
To:   opacity 1, translateY(0)
Time: 0.3s ease-in

Button Hover:
Transform: translateY(-2px)
Shadow:    0 10px 20px rgba(22, 163, 74, 0.3)

Progress Bar:
Width:     0-100% (width updates)
Duration:  0.3s ease
```

## Responsive Design

```
Mobile (< 640px):
- Single column layout
- Full width buttons
- Stacked chips
- Optimized spacing

Tablet (640px - 1024px):
- Optimized padding
- Readable font sizes
- Touch-friendly buttons

Desktop (> 1024px):
- Max width 640px centered
- Smooth transitions
- Full hover effects
```

## Form Submission Summary

| Field | Type | Required | Format | Validation |
|-------|------|----------|--------|------------|
| gender | string | Yes | Chip selection | male\|female\|other |
| age | number | Yes | Integer | 13-120 |
| height_cm | decimal | Yes | Number | > 0 |
| current_weight_kg | decimal | Yes | Number | > 0 |
| activity_level | string | Yes | Chip selection | predefined list |
| primary_goal | string | Yes | Chip selection | predefined list |
| diet_type | string | Yes | Chip selection | predefined list |
| allergies | string | No | Comma-separated | user input |
| favorite_foods | string | No | Comma-separated | user input |
