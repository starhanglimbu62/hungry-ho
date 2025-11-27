#!/usr/bin/env python3
"""
OAuth Flow Testing Utility

Test Google and Facebook OAuth token verification without requiring
actual user interaction. This is useful for development and debugging.

Usage:
    python scripts/test_oauth_flows.py --help
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse
from pathlib import Path

# Add parent directory to path for Django imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')

import django
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def test_google_token_verification(id_token, client_id):
    """Test Google token verification."""
    print("\n" + "="*60)
    print("TESTING GOOGLE TOKEN VERIFICATION")
    print("="*60)
    
    print(f"\nToken (first 50 chars): {id_token[:50]}...")
    
    try:
        url = 'https://oauth2.googleapis.com/tokeninfo'
        params = urllib.parse.urlencode({'id_token': id_token})
        full_url = f"{url}?{params}"
        
        print(f"\n📡 Verifying token with Google: {url}")
        
        with urllib.request.urlopen(full_url, timeout=5) as resp:
            body = resp.read().decode('utf-8')
            info = json.loads(body)
        
        print("✅ Token verification successful!")
        print("\nToken Information:")
        for key in ['aud', 'email', 'email_verified', 'name', 'picture']:
            value = info.get(key)
            if value:
                print(f"  • {key}: {value}")
        
        # Validate audience
        if client_id and info.get('aud') != client_id:
            print(f"\n⚠️  WARNING: Token audience ({info.get('aud')}) doesn't match configured client ID")
        
        return info
    
    except Exception as e:
        print(f"❌ Token verification failed: {str(e)}")
        return None

def test_facebook_token_verification(access_token):
    """Test Facebook token verification."""
    print("\n" + "="*60)
    print("TESTING FACEBOOK TOKEN VERIFICATION")
    print("="*60)
    
    print(f"\nToken (first 50 chars): {access_token[:50]}...")
    
    try:
        url = 'https://graph.facebook.com/me'
        params = urllib.parse.urlencode({
            'access_token': access_token,
            'fields': 'id,email,name,picture'
        })
        full_url = f"{url}?{params}"
        
        print(f"\n📡 Verifying token with Facebook: {url}")
        
        with urllib.request.urlopen(full_url, timeout=5) as resp:
            body = resp.read().decode('utf-8')
            info = json.loads(body)
        
        if 'error' in info:
            error_msg = info['error'].get('message', 'Unknown error')
            print(f"❌ Token verification failed: {error_msg}")
            return None
        
        print("✅ Token verification successful!")
        print("\nToken Information:")
        for key in ['id', 'email', 'name']:
            value = info.get(key)
            if value:
                print(f"  • {key}: {value}")
        
        return info
    
    except Exception as e:
        print(f"❌ Token verification failed: {str(e)}")
        return None

def test_user_creation():
    """Test that OAuth users can be created."""
    print("\n" + "="*60)
    print("TESTING USER CREATION")
    print("="*60)
    
    test_email = f"test-oauth-{os.getpid()}@example.com"
    test_username = test_email.split('@')[0]
    
    print(f"\nTest user:")
    print(f"  • Email: {test_email}")
    print(f"  • Username: {test_username}")
    
    try:
        user, created = User.objects.get_or_create(
            email=test_email,
            defaults={'username': test_username}
        )
        
        if created:
            print("\n✅ New user created successfully!")
            user.is_active = True
            user.email_confirmed = True
            user.set_unusable_password()
            user.save()
            print(f"  • User ID: {user.id}")
            print(f"  • Active: {user.is_active}")
            print(f"  • Email confirmed: {user.email_confirmed}")
        else:
            print(f"\n✅ User already exists (ID: {user.id})")
        
        return user
    
    except Exception as e:
        print(f"❌ User creation failed: {str(e)}")
        return None

def show_oauth_endpoints():
    """Show available OAuth endpoints."""
    print("\n" + "="*60)
    print("AVAILABLE OAUTH ENDPOINTS")
    print("="*60)
    
    endpoints = [
        {
            'name': 'Google Sign-In',
            'endpoint': 'POST /api/auth/google/',
            'payload': '{"id_token": "..."}',
            'docs': 'Exchange Google ID token for auth token'
        },
        {
            'name': 'Facebook Sign-In',
            'endpoint': 'POST /api/auth/facebook/',
            'payload': '{"access_token": "..."}',
            'docs': 'Exchange Facebook access token for auth token'
        },
    ]
    
    for ep in endpoints:
        print(f"\n• {ep['name']}")
        print(f"  Endpoint: {ep['endpoint']}")
        print(f"  Payload: {ep['payload']}")
        print(f"  Description: {ep['docs']}")

def main():
    parser = argparse.ArgumentParser(
        description='Test OAuth flows and token verification'
    )
    parser.add_argument('--google-token', help='Test Google ID token')
    parser.add_argument('--facebook-token', help='Test Facebook access token')
    parser.add_argument('--show-endpoints', action='store_true', help='Show OAuth endpoints')
    parser.add_argument('--test-user-creation', action='store_true', help='Test OAuth user creation')
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("🍴 HUNGRY HO - OAUTH TESTING UTILITY")
    print("="*60)
    
    if args.show_endpoints:
        show_oauth_endpoints()
    
    if args.google_token:
        from django.conf import settings
        client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
        test_google_token_verification(args.google_token, client_id)
    
    if args.facebook_token:
        test_facebook_token_verification(args.facebook_token)
    
    if args.test_user_creation:
        test_user_creation()
    
    if not any([args.google_token, args.facebook_token, args.show_endpoints, args.test_user_creation]):
        print("\n📝 No action specified. Use --help for available options:")
        print("""
Examples:
  # Show available endpoints
  python scripts/test_oauth_flows.py --show-endpoints
  
  # Test Google token verification
  python scripts/test_oauth_flows.py --google-token "your-id-token-here"
  
  # Test Facebook token verification
  python scripts/test_oauth_flows.py --facebook-token "your-access-token-here"
  
  # Test user creation
  python scripts/test_oauth_flows.py --test-user-creation
        """)

if __name__ == '__main__':
    main()
