# Quick Start: Phase 4 - Celery & Background Tasks

## Current State (After Phase 3)

✅ You now have:
- Working MealPlan generator that persists to DB
- 8 test recipes
- Full API endpoints (generate, list, retrieve)
- 11 passing unit tests
- Proper user authentication & authorization

---

## Phase 4 Tasks (Recommended Order)

### Task 1: Celery Configuration
**Objective:** Set up async task processing

**Files to modify:**
- `hungryho/settings.py` — Add Celery config
- `hungryho/celery.py` — Create (new file)
- `hungryho/__init__.py` — Import Celery app

**Implementation:**
```python
# hungryho/celery.py
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')

app = Celery('hungryho')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
```

**Requirements to add:**
```bash
celery[redis]==5.3.4
redis==5.0.1
```

### Task 2: Background Generation Task
**Objective:** Generate meal plans asynchronously

**File:** `nutrition/tasks.py` (new file)

**Code structure:**
```python
from celery import shared_task

@shared_task
def generate_meal_plan_async(user_id, start_date, days, meals_per_day):
    """Generate meal plan in background."""
    user = User.objects.get(id=user_id)
    gen = MealPlanGenerator(user=user)
    result = gen.generate(start_date, days, meals_per_day, persist=True)
    return result['mealplan_id']
```

### Task 3: Scheduled Generation
**Objective:** Auto-generate plans on a schedule

**In `hungryho/settings.py`:**
```python
CELERY_BEAT_SCHEDULE = {
    'generate-weekly-plans': {
        'task': 'nutrition.tasks.generate_weekly_plans',
        'schedule': crontab(hour=0, minute=0, day_of_week=0),  # Weekly on Sunday
    },
}
```

### Task 4: Expiry Notifications
**Objective:** Notify users when meal plans are expiring

**File:** `nutrition/tasks.py` (add to existing file)

**Code structure:**
```python
@shared_task
def notify_expiring_plans():
    """Send notifications for plans expiring in 3 days."""
    expiring = MealPlan.objects.filter(
        end_date=date.today() + timedelta(days=3),
        is_active=True
    )
    for plan in expiring:
        # Send email or notification
        pass
```

### Task 5: Recipe Refresh Task
**Objective:** Periodically refresh recipe popularity scores

**File:** `recipes/tasks.py` (new file)

**Code structure:**
```python
@shared_task
def refresh_recipe_scores():
    """Update recipe popularity based on usage."""
    recipes = Recipe.objects.all()
    for recipe in recipes:
        usage_count = Meal.objects.filter(recipe=recipe).count()
        recipe.popularity_score = usage_count
        recipe.save()
```

---

## Integration Points

### 1. API Endpoint Updates
Modify `nutrition/api.py` to support async:

```python
@action(detail=False, methods=['post'])
def generate_async(self, request):
    """Generate meal plan asynchronously."""
    # Extract parameters
    task = generate_meal_plan_async.delay(
        user_id=request.user.id,
        start_date=start_date,
        days=days,
        meals_per_day=meals_per_day
    )
    return Response({'task_id': task.id}, status=202)

@action(detail=False, methods=['get'])
def task_status(self, request):
    """Check async task status."""
    task_id = request.query_params.get('task_id')
    result = AsyncResult(task_id)
    return Response({'status': result.state, 'result': result.result})
```

### 2. New Endpoints
- `POST /api/mealplans/generate-async/` — Start async generation, return task_id
- `GET /api/mealplans/task-status/?task_id=xxx` — Check generation progress

### 3. Database Changes
Add fields to MealPlan for async tracking:
```python
celery_task_id = models.CharField(max_length=255, blank=True, null=True)
status = models.CharField(max_length=50, default='pending')  # pending, processing, complete, failed
```

---

## Testing Phase 4

### Unit Tests
Create `nutrition/test_tasks.py`:

```python
from django.test import TestCase
from nutrition.tasks import generate_meal_plan_async

class CeleryTaskTestCase(TestCase):
    def test_generate_meal_plan_async(self):
        """Test async generation task."""
        task = generate_meal_plan_async.apply_async(
            args=[self.user.id, date.today(), 3, 2]
        )
        self.assertTrue(task.id)
        # Wait for result
        result = task.get(timeout=10)
        self.assertIsNotNone(result)
```

### Local Testing
```bash
# Terminal 1: Run Celery worker
celery -A hungryho worker -l info

# Terminal 2: Run Beat scheduler
celery -A hungryho beat -l info

# Terminal 3: Run tests
python manage.py test nutrition.test_tasks
```

---

## Success Criteria for Phase 4

- [ ] Celery configured and running
- [ ] Background generation task working
- [ ] Async API endpoints implemented
- [ ] Scheduled generation working
- [ ] Expiry notifications implemented
- [ ] Task status tracking working
- [ ] All tasks have unit tests
- [ ] Documentation updated

---

## Estimated Effort

| Task | Time | Priority |
|------|------|----------|
| Celery setup | 1-2h | High |
| Async generation | 1-2h | High |
| Scheduled jobs | 1h | Medium |
| Notifications | 1-2h | Medium |
| Testing | 2-3h | High |
| **Total** | **6-10h** | — |

---

## Resources

- Celery docs: https://docs.celeryproject.org/
- Redis setup: https://redis.io/docs/getting-started/
- Django Celery: https://docs.celeryproject.org/en/stable/django/
- Celery Beat: https://docs.celeryproject.org/en/stable/userguide/periodic-tasks.html

---

## Common Issues & Solutions

### Redis Connection Error
```bash
# Start Redis server
redis-server

# Or with Docker
docker run -d -p 6379:6379 redis:latest
```

### Celery Worker Not Processing Tasks
```bash
# Check if worker is running
ps aux | grep celery

# Restart worker with verbose output
celery -A hungryho worker -l debug
```

### Tasks Stuck in Queue
```bash
# Flush Celery cache
celery -A hungryho purge
```

---

## Next Phase (Phase 5)

After Phase 4 completes:
- Scaffold React frontend
- Build meal plan visualization
- Add recipe browser UI
- Implement user preferences
- Or create interactive API documentation (Swagger/OpenAPI)

---

**Ready to start Phase 4? Let me know!**
