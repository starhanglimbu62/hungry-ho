"""
SEO Configuration and Utilities for Hungry Ho

This module provides SEO-optimized configurations, meta tag generation,
and structured data for search engine optimization.
"""

# SEO Meta Tags Configuration
SEO_META_TAGS = {
    'home': {
        'title': 'Hungry Ho - Personalized Meal Planning & Nutrition Tracking',
        'description': 'Plan your meals, track your nutrition, and achieve your health goals with Hungry Ho. '
                      'Get personalized meal plans based on your dietary preferences and fitness objectives.',
        'keywords': 'meal planning, nutrition tracking, recipe suggestions, diet, healthy eating, fitness',
    },
    'recipes': {
        'title': 'Recipes - Healthy & Delicious Meal Ideas | Hungry Ho',
        'description': 'Discover hundreds of healthy recipes tailored to your dietary preferences. '
                      'Browse by cuisine, ingredients, or nutrition goals.',
        'keywords': 'recipes, healthy recipes, meal ideas, cooking, food preparation',
    },
    'nutrition': {
        'title': 'Nutrition Tracking & Macro Calculator | Hungry Ho',
        'description': 'Track your daily nutrition intake, monitor macros, and achieve your dietary goals. '
                      'Get personalized nutrition recommendations based on your profile.',
        'keywords': 'nutrition tracking, macro calculator, calorie counter, nutritionist, dietary goals',
    },
    'meals': {
        'title': 'Meal Plans - Custom Nutrition Plans | Hungry Ho',
        'description': 'Get personalized meal plans designed for your fitness goals. '
                      'Choose from breakfast, lunch, dinner, and snack suggestions.',
        'keywords': 'meal plans, weekly meals, nutrition plans, meal prep, diet plans',
    },
}

# Structured Data Configuration for Schema.org
STRUCTURED_DATA = {
    'organization': {
        '@context': 'https://schema.org',
        '@type': 'Organization',
        'name': 'Hungry Ho',
        'description': 'A comprehensive meal planning and nutrition tracking platform',
        'url': 'https://hungryho.com',
        'logo': 'https://hungryho.com/static/images/logo.png',
        'sameAs': [
            'https://www.facebook.com/hungryho',
            'https://www.twitter.com/hungryho',
            'https://www.instagram.com/hungryho',
        ],
    },
    'website': {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        'name': 'Hungry Ho',
        'url': 'https://hungryho.com',
        'searchAction': {
            '@type': 'SearchAction',
            'target': {
                '@type': 'EntryPoint',
                'urlTemplate': 'https://hungryho.com/search/?q={search_term_string}'
            },
            'query-input': 'required name=search_term_string',
        },
    },
}

# Performance Optimization Settings
PERFORMANCE_CONFIG = {
    'enable_compression': True,
    'enable_caching': True,
    'cache_timeout': 3600,  # 1 hour
    'lazy_load_images': True,
    'minify_css': True,
    'minify_js': True,
    'cdn_enabled': True,
    'cdn_url': 'https://cdn.example.com',
}

# Mobile SEO Configuration
MOBILE_CONFIG = {
    'responsive_design': True,
    'mobile_friendly': True,
    'app_links': {
        'ios': 'https://apps.apple.com/app/hungryho',
        'android': 'https://play.google.com/store/apps/details?id=com.hungryho',
    },
}

def get_seo_context(request, page_type='default'):
    """
    Generate SEO context for a page.
    
    Args:
        request: Django request object
        page_type: Type of page (home, recipes, nutrition, meals, etc.)
        
    Returns:
        Dictionary with SEO-optimized meta tags
    """
    meta = SEO_META_TAGS.get(page_type, SEO_META_TAGS['home'])
    
    return {
        'meta_title': meta['title'],
        'meta_description': meta['description'],
        'meta_keywords': meta['keywords'],
        'canonical_url': request.build_absolute_uri(),
        'og_title': meta['title'],
        'og_description': meta['description'],
        'og_url': request.build_absolute_uri(),
        'twitter_title': meta['title'],
        'twitter_description': meta['description'],
    }
