"""
Code Optimization & Utility Functions for Hungry Ho

This module provides utility functions for common operations,
performance optimization, and code reusability.
"""

import logging
from functools import wraps
from django.core.cache import cache
from django.db.models import QuerySet, Prefetch
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.http import condition
from django.utils.http import http_date
import time

logger = logging.getLogger(__name__)


# ============================================================================
# CACHING DECORATORS
# ============================================================================

def cache_result(timeout=3600):
    """
    Decorator to cache function results.
    
    Args:
        timeout: Cache timeout in seconds (default: 1 hour)
        
    Example:
        @cache_result(timeout=1800)
        def get_user_recipes(user_id):
            return Recipe.objects.filter(user_id=user_id)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}_{str(args)}_{str(kwargs)}"
            
            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                logger.debug(f"Cache hit for {cache_key}")
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, timeout)
            logger.debug(f"Cached result for {cache_key} (timeout: {timeout}s)")
            return result
        
        return wrapper
    return decorator


def cache_view_by_user(timeout=3600):
    """
    Decorator to cache view results per user.
    
    Args:
        timeout: Cache timeout in seconds
        
    Example:
        @cache_view_by_user(timeout=1800)
        def user_dashboard(request):
            ...
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return view_func(request, *args, **kwargs)
            
            cache_key = f"{view_func.__name__}_user_{request.user.id}"
            result = cache.get(cache_key)
            
            if result is not None:
                logger.debug(f"Cache hit for user {request.user.id}")
                return result
            
            result = view_func(request, *args, **kwargs)
            cache.set(cache_key, result, timeout)
            return result
        
        return wrapper
    return decorator


# ============================================================================
# PERFORMANCE DECORATORS
# ============================================================================

def time_function(func):
    """
    Decorator to measure function execution time.
    Useful for performance monitoring and optimization.
    
    Example:
        @time_function
        def expensive_calculation():
            ...
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        execution_time = end_time - start_time
        logger.info(f"{func.__name__} took {execution_time:.2f} seconds")
        
        # Log warning if execution takes too long
        if execution_time > 1.0:
            logger.warning(f"Slow function alert: {func.__name__} took {execution_time:.2f}s")
        
        return result
    
    return wrapper


def log_database_queries(func):
    """
    Decorator to log database queries for debugging.
    Only logs in DEBUG mode.
    
    Example:
        @log_database_queries
        def get_user_data(user_id):
            ...
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        from django.conf import settings
        from django.db import connection
        from django.test.utils import CaptureQueriesContext
        
        if not settings.DEBUG:
            return func(*args, **kwargs)
        
        with CaptureQueriesContext(connection) as context:
            result = func(*args, **kwargs)
        
        if context.captured_queries:
            logger.debug(f"\n{func.__name__} executed {len(context.captured_queries)} queries:")
            for query in context.captured_queries:
                logger.debug(f"  - Time: {query['time']:.3f}s | SQL: {query['sql'][:100]}...")
        
        return result
    
    return wrapper


# ============================================================================
# QUERY OPTIMIZATION UTILITIES
# ============================================================================

def optimize_queryset(queryset, select_related=None, prefetch_related=None):
    """
    Optimize queryset with select_related and prefetch_related.
    
    Args:
        queryset: Django QuerySet
        select_related: List of related fields to join
        prefetch_related: List of related fields to prefetch
        
    Returns:
        Optimized QuerySet
        
    Example:
        recipes = Recipe.objects.all()
        recipes = optimize_queryset(
            recipes,
            select_related=['user', 'category'],
            prefetch_related=['ingredients', 'steps']
        )
    """
    if select_related:
        for field in select_related:
            queryset = queryset.select_related(field)
    
    if prefetch_related:
        for field in prefetch_related:
            queryset = queryset.prefetch_related(field)
    
    return queryset


def get_or_none(model, **kwargs):
    """
    Safe get_or_none for models (returns None instead of exception).
    
    Args:
        model: Django model class
        **kwargs: Query parameters
        
    Returns:
        Model instance or None
        
    Example:
        user = get_or_none(User, username='john')
        if user is None:
            print("User not found")
    """
    try:
        return model.objects.get(**kwargs)
    except model.DoesNotExist:
        return None
    except model.MultipleObjectsReturned:
        logger.warning(f"Multiple {model.__name__} objects found with {kwargs}")
        return model.objects.filter(**kwargs).first()


# ============================================================================
# DATA FORMATTING UTILITIES
# ============================================================================

def format_nutrition_data(calories, protein, carbs, fat):
    """
    Format nutrition data with proper rounding and validation.
    
    Args:
        calories: Calorie count
        protein: Protein in grams
        carbs: Carbohydrates in grams
        fat: Fat in grams
        
    Returns:
        Dictionary with formatted nutrition data
        
    Example:
        nutrition = format_nutrition_data(2000, 150, 250, 65)
        # {'calories': 2000, 'protein': 150.0, 'carbs': 250.0, 'fat': 65.0}
    """
    try:
        return {
            'calories': int(calories) if calories else 0,
            'protein': round(float(protein) if protein else 0, 1),
            'carbs': round(float(carbs) if carbs else 0, 1),
            'fat': round(float(fat) if fat else 0, 1),
        }
    except (ValueError, TypeError) as e:
        logger.error(f"Error formatting nutrition data: {e}")
        return {
            'calories': 0,
            'protein': 0.0,
            'carbs': 0.0,
            'fat': 0.0,
        }


def slugify_field(value):
    """
    Convert a string to a URL-friendly slug.
    
    Args:
        value: String to slugify
        
    Returns:
        Slugified string
        
    Example:
        slug = slugify_field("Chicken Biryani")
        # "chicken-biryani"
    """
    from django.utils.text import slugify
    return slugify(str(value))[:200]


# ============================================================================
# VALIDATION UTILITIES
# ============================================================================

def validate_nutrition_data(calories, protein, carbs, fat):
    """
    Validate nutrition data for reasonable values.
    
    Args:
        calories: Calorie count
        protein: Protein in grams
        carbs: Carbohydrates in grams
        fat: Fat in grams
        
    Returns:
        Tuple of (is_valid, error_message)
        
    Example:
        is_valid, error = validate_nutrition_data(2000, 150, 250, 65)
        if not is_valid:
            print(f"Invalid nutrition data: {error}")
    """
    try:
        calories = float(calories) if calories else 0
        protein = float(protein) if protein else 0
        carbs = float(carbs) if carbs else 0
        fat = float(fat) if fat else 0
        
        # Validate reasonable ranges
        if calories < 0 or calories > 5000:
            return False, "Calories must be between 0 and 5000"
        
        if protein < 0 or protein > 500:
            return False, "Protein must be between 0 and 500g"
        
        if carbs < 0 or carbs > 500:
            return False, "Carbs must be between 0 and 500g"
        
        if fat < 0 or fat > 500:
            return False, "Fat must be between 0 and 500g"
        
        return True, ""
    
    except (ValueError, TypeError) as e:
        return False, f"Invalid nutrition data: {str(e)}"


def validate_email(email):
    """
    Validate email format.
    
    Args:
        email: Email address
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"


# ============================================================================
# SEO UTILITIES
# ============================================================================

def generate_meta_tags(title, description, keywords, image=None, url=None):
    """
    Generate SEO meta tags for a page.
    
    Args:
        title: Page title
        description: Meta description
        keywords: Comma-separated keywords
        image: Image URL for Open Graph
        url: Canonical URL
        
    Returns:
        Dictionary with meta tag information
        
    Example:
        meta_tags = generate_meta_tags(
            title="Chicken Biryani Recipe",
            description="Learn how to make authentic chicken biryani",
            keywords="recipe, biryani, chicken, cooking"
        )
    """
    return {
        'title': title[:60],  # Google displays ~60 chars
        'description': description[:160],  # Google displays ~160 chars
        'keywords': keywords,
        'og_title': title,
        'og_description': description,
        'og_image': image,
        'og_url': url,
        'twitter_title': title[:70],
        'twitter_description': description,
    }


def generate_canonical_url(request, path=None):
    """
    Generate canonical URL for SEO.
    
    Args:
        request: Django request object
        path: Optional path to append
        
    Returns:
        Canonical URL string
        
    Example:
        canonical = generate_canonical_url(request, '/recipes/')
    """
    scheme = 'https' if request.is_secure() else 'http'
    host = request.get_host()
    path = path or request.path
    return f"{scheme}://{host}{path}"


# ============================================================================
# LOGGING UTILITIES
# ============================================================================

class StructuredLogger:
    """
    Structured logging for better log analysis and monitoring.
    
    Example:
        log = StructuredLogger('recipes.views')
        log.info("Recipe created", user_id=123, recipe_id=456)
    """
    
    def __init__(self, logger_name):
        self.logger = logging.getLogger(logger_name)
    
    def _format_message(self, message, **kwargs):
        """Format message with structured data."""
        extra = ' | '.join(f"{k}={v}" for k, v in kwargs.items())
        return f"{message} | {extra}" if extra else message
    
    def info(self, message, **kwargs):
        """Log info message."""
        self.logger.info(self._format_message(message, **kwargs))
    
    def warning(self, message, **kwargs):
        """Log warning message."""
        self.logger.warning(self._format_message(message, **kwargs))
    
    def error(self, message, **kwargs):
        """Log error message."""
        self.logger.error(self._format_message(message, **kwargs))
    
    def debug(self, message, **kwargs):
        """Log debug message."""
        self.logger.debug(self._format_message(message, **kwargs))


# ============================================================================
# BATCH OPERATIONS UTILITIES
# ============================================================================

def batch_create_objects(model, objects_data, batch_size=1000):
    """
    Create multiple objects efficiently using bulk_create.
    
    Args:
        model: Django model class
        objects_data: List of dictionaries with object data
        batch_size: Number of objects to create per batch
        
    Returns:
        List of created objects
        
    Example:
        recipes_data = [
            {'name': 'Biryani', 'cuisine': 'Indian'},
            {'name': 'Pad Thai', 'cuisine': 'Thai'},
        ]
        created = batch_create_objects(Recipe, recipes_data)
    """
    objects = [model(**data) for data in objects_data]
    created = []
    
    for i in range(0, len(objects), batch_size):
        batch = objects[i:i + batch_size]
        created.extend(model.objects.bulk_create(batch, ignore_conflicts=True))
        logger.info(f"Created {len(batch)} {model.__name__} objects")
    
    return created


def batch_update_objects(model, filter_kwargs, update_kwargs, batch_size=1000):
    """
    Update multiple objects efficiently.
    
    Args:
        model: Django model class
        filter_kwargs: Query filter parameters
        update_kwargs: Fields to update
        batch_size: Number of objects to update per batch
        
    Returns:
        Number of updated objects
        
    Example:
        count = batch_update_objects(
            Recipe,
            {'cuisine': 'Indian'},
            {'is_vegetarian': True}
        )
    """
    queryset = model.objects.filter(**filter_kwargs)
    total_count = queryset.count()
    updated_count = 0
    
    for i in range(0, total_count, batch_size):
        batch = queryset[i:i + batch_size]
        updated = batch.update(**update_kwargs)
        updated_count += updated
        logger.info(f"Updated {updated} {model.__name__} objects")
    
    return updated_count
