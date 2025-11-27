"""
User Profile API - Handle user onboarding, profile management, and preference updates.
"""

from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.utils import timezone

from nutrition.services.macro_calculator import MacroCalculator
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.contrib.auth import login as django_login
import json
import urllib.request
import urllib.parse
from django.conf import settings
from .utils import generate_email_token, verify_email_token, send_confirmation_email

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Serialize user profile data for onboarding and display."""
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            # Health metrics
            'height_cm', 'current_weight_kg', 'target_weight_kg', 'age', 'gender',
            'activity_level', 'cooking_skill',
            # Goals & diet
            'primary_goal', 'diet_type',
            # Preferences
            'allergies', 'disliked_ingredients', 'favorite_foods', 'preferred_cuisine_regions',
            'meal_count_per_day', 'budget_level', 'budget_per_day_npr',
            # Macro targets
            'target_calories', 'target_protein_g', 'target_carbs_g', 'target_fat_g',
            # Status
            'is_setup_complete', 'preferences_updated_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_setup_complete']


class OnboardingSerializer(serializers.Serializer):
    """Serializer for onboarding data submission."""
    
    # Step 1: Basic Health Metrics
    height_cm = serializers.DecimalField(max_digits=5, decimal_places=2, required=True)
    current_weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2, required=True)
    age = serializers.IntegerField(required=True, min_value=13, max_value=120)
    gender = serializers.ChoiceField(choices=['male', 'female', 'other'], required=True)
    
    # Step 2: Activity & Goals
    activity_level = serializers.ChoiceField(
        choices=['sedentary', 'light', 'moderate', 'active', 'very_active'],
        required=True
    )
    primary_goal = serializers.ChoiceField(
        choices=['lose_weight', 'gain_muscle', 'maintain', 'improve_health'],
        required=True
    )
    target_weight_kg = serializers.DecimalField(
        max_digits=5, decimal_places=2, required=False, allow_null=True
    )
    
    # Step 3: Diet Type
    diet_type = serializers.ChoiceField(
        choices=[
            'omnivore', 'vegetarian', 'vegan', 'pescatarian', 'hindu',
            'muslim', 'keto', 'paleo', 'gluten_free', 'dairy_free'
        ],
        required=True
    )
    
    # Step 4: Allergies
    allergies = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    disliked_ingredients = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    favorite_foods = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    
    # Step 5: Cuisine Preferences
    preferred_cuisine_regions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    
    # Step 6: Budget & Cooking
    budget_level = serializers.ChoiceField(
        choices=['low', 'medium', 'high'],
        required=True
    )
    budget_per_day_npr = serializers.DecimalField(
        max_digits=8, decimal_places=2, required=False, allow_null=True
    )
    cooking_skill = serializers.ChoiceField(
        choices=['beginner', 'intermediate', 'advanced'],
        required=True
    )
    
    # Step 7: Meals per day
    meal_count_per_day = serializers.IntegerField(
        required=True, min_value=1, max_value=6
    )


class MacroTargetsSerializer(serializers.Serializer):
    """Serializer for calculated macro targets."""
    
    daily_calories = serializers.IntegerField()
    daily_protein_g = serializers.IntegerField()
    daily_carbs_g = serializers.IntegerField()
    daily_fat_g = serializers.IntegerField()
    bmr = serializers.IntegerField()
    tdee = serializers.IntegerField()


class UserProfileViewSet(viewsets.ViewSet):
    """
    User profile management endpoint.
    
    Endpoints:
    - GET /api/users/profile/ - Get current user profile
    - PUT /api/users/profile/ - Update user profile
    - POST /api/users/onboard/ - Complete onboarding
    - POST /api/users/calculate-macros/ - Calculate macro targets
    """
    
    permission_classes = [IsAuthenticated]
    
    def retrieve(self, request):
        """Get current user profile."""
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    def update(self, request):
        """Update user profile (partial or full)."""
        user = request.user
        serializer = UserProfileSerializer(data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Update user fields
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        
        # Recalculate macros if physical metrics changed
        if any(k in serializer.validated_data for k in 
               ['current_weight_kg', 'height_cm', 'age', 'activity_level', 'primary_goal']):
            RecalculateMacrosHelper(user).execute()
        
        user.preferences_updated_at = timezone.now()
        user.save()
        
        return Response(UserProfileSerializer(user).data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def onboard(self, request):
        """
        Complete initial onboarding with all user preferences.
        Validates all required fields and calculates macro targets.
        """
        serializer = OnboardingSerializer(data=request.data)
        
        if not serializer.is_valid():
            # Wrap field errors under 'error' key for consistent client handling
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        
        # Update user with onboarding data
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        
        # Calculate macro targets based on metrics + goals
        RecalculateMacrosHelper(user).execute()
        
        user.is_setup_complete = True
        user.preferences_updated_at = timezone.now()
        user.save()
        
        return Response(
            {
                'profile': UserProfileSerializer(user).data,
                'message': 'Onboarding completed successfully!'
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['post'])
    def calculate_macros(self, request):
        """
        Calculate macro targets based on health metrics.
        
        Request body should include:
        - height_cm, current_weight_kg, age, gender, activity_level, primary_goal
        
        Returns calculated TDEE and macro breakdown.
        """
        required_fields = ['height_cm', 'current_weight_kg', 'age', 'activity_level', 'primary_goal']
        
        # Use request data or current user data
        data = request.data if request.data else {
            'height_cm': request.user.height_cm,
            'current_weight_kg': request.user.current_weight_kg,
            'age': request.user.age,
            'gender': getattr(request.user, 'gender', 'male'),
            'activity_level': request.user.activity_level or 'moderate',
            'primary_goal': request.user.primary_goal or 'maintain',
            'diet_type': getattr(request.user, 'diet_type', 'omnivore'),
        }
        
        # Validate required fields
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return Response(
                {'error': f'Missing required fields: {", ".join(missing)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            result = MacroCalculator.calculate_full_profile(
                weight_kg=float(data['current_weight_kg']),
                height_cm=float(data['height_cm']),
                age=int(data['age']),
                gender=data.get('gender', 'male'),
                activity_level=data['activity_level'],
                goal=data['primary_goal'],
                diet_type=data.get('diet_type', 'omnivore'),
            )
            
            return Response(MacroTargetsSerializer(result).data, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response(
                {'error': f'Macro calculation failed: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['post'])
    def validate_preferences(self, request):
        """
        Validate user's diet preferences won't result in empty recipe set.
        
        Returns validation status and available recipe count.
        """
        from recipes.services import RecipeFilter
        
        user = request.user
        
        # If onboarding data in request, apply temporarily for validation
        if request.data:
            for field in ['diet_type', 'allergies', 'disliked_ingredients', 'preferred_cuisine_regions']:
                if field in request.data:
                    setattr(user, field, request.data[field])
        
        is_valid, available_count, message = RecipeFilter.validate_preferences(user)
        
        return Response({
            'is_valid': is_valid,
            'available_recipes': available_count,
            'message': message,
        }, status=status.HTTP_200_OK)


class EmailConfirmAPIView(APIView):
    """Confirm user email using signed token.

    GET or POST with `token` parameter will confirm the email and activate
    the user account.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        token = request.GET.get('token')
        if not token:
            return Response({'error': 'Missing token'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            payload = verify_email_token(token)
            user = get_object_or_404(User, id=payload.get('user_id'))
            user.is_active = True
            user.email_confirmed = True
            user.save()
            return Response({'status': 'confirmed', 'email': user.email}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': f'Invalid or expired token: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request):
        token = request.data.get('token')
        if not token:
            return Response({'error': 'Missing token'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            payload = verify_email_token(token)
            user = get_object_or_404(User, id=payload.get('user_id'))
            user.is_active = True
            user.email_confirmed = True
            user.save()
            return Response({'status': 'confirmed', 'email': user.email}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': f'Invalid or expired token: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)


class GoogleSignInAPIView(APIView):
    """Exchange a Google ID token from the client for a local auth token.

    Client should POST { "id_token": "..." }. The view will verify the token
    with Google's tokeninfo endpoint, create or lookup a user by email, and
    return a DRF token.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        id_token = request.data.get('id_token')
        if not id_token:
            return Response({'error': 'Missing id_token'}, status=status.HTTP_400_BAD_REQUEST)

        # Verify token with Google's tokeninfo endpoint
        try:
            url = 'https://oauth2.googleapis.com/tokeninfo'
            params = urllib.parse.urlencode({'id_token': id_token})
            full = f"{url}?{params}"
            with urllib.request.urlopen(full, timeout=5) as resp:
                body = resp.read().decode('utf-8')
                info = json.loads(body)
        except Exception as e:
            return Response({'error': f'Failed to verify Google token: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

        # tokeninfo returns 'email' and 'email_verified'
        # Basic checks: email present and verified
        email = info.get('email')
        email_verified = info.get('email_verified') in ('true', True)
        if not email or not email_verified:
            return Response({'error': 'Google account email not verified'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate audience (aud) matches our configured GOOGLE_CLIENT_ID when set
        aud = info.get('aud')
        configured_aud = getattr(settings, 'GOOGLE_CLIENT_ID', '')
        if configured_aud:
            aud_ok = False
            if isinstance(aud, (list, tuple)):
                aud_ok = configured_aud in aud
            else:
                aud_ok = (str(aud) == str(configured_aud))

            if not aud_ok:
                return Response({'error': 'Token audience does not match application client id'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate issuer (iss) is a Google issuer
        iss = info.get('iss')
        if iss not in (None, 'https://accounts.google.com', 'accounts.google.com'):
            return Response({'error': 'Invalid token issuer'}, status=status.HTTP_400_BAD_REQUEST)

        # Get or create a user
        username = email.split('@')[0]
        user, created = User.objects.get_or_create(email=email, defaults={'username': username})
        if created:
            # New users from Google are marked active + email_confirmed
            user.is_active = True
            user.email_confirmed = True
            user.set_unusable_password()
            user.save()

        # Ensure email_confirmed true for existing user
        if not user.email_confirmed:
            user.email_confirmed = True
            user.save()

        # Also create a server-side session so web clients can use session auth
        try:
            django_login(request, user)
        except Exception:
            # Ignore session failures for token-only clients
            pass

        # Create or get auth token
        token_obj, _ = Token.objects.get_or_create(user=user)

        return Response({'token': token_obj.key, 'user': UserProfileSerializer(user).data}, status=status.HTTP_200_OK)


class FacebookSignInAPIView(APIView):
    """Exchange a Facebook access token from the client for a local auth token.

    Client should POST { "access_token": "..." }. The view will verify the token
    with Facebook's Graph API, create or lookup a user by email, and return a DRF token.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        access_token = request.data.get('access_token')
        if not access_token:
            return Response({'error': 'Missing access_token'}, status=status.HTTP_400_BAD_REQUEST)

        # Verify token with Facebook Graph API
        try:
            url = 'https://graph.facebook.com/me'
            params = urllib.parse.urlencode({
                'access_token': access_token,
                'fields': 'id,email,name,picture'
            })
            full = f"{url}?{params}"
            with urllib.request.urlopen(full, timeout=5) as resp:
                body = resp.read().decode('utf-8')
                info = json.loads(body)
        except Exception as e:
            return Response({'error': f'Failed to verify Facebook token: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for errors in response
        if 'error' in info:
            error_msg = info.get('error', {}).get('message', 'Unknown error')
            return Response({'error': f'Facebook API error: {error_msg}'}, status=status.HTTP_400_BAD_REQUEST)

        # Get email from Facebook response
        email = info.get('email')
        if not email:
            return Response({'error': 'Facebook account email not accessible'}, status=status.HTTP_400_BAD_REQUEST)

        # Get or create a user
        username = email.split('@')[0]
        user, created = User.objects.get_or_create(email=email, defaults={'username': username})
        if created:
            # New users from Facebook are marked active + email_confirmed
            user.is_active = True
            user.email_confirmed = True
            user.set_unusable_password()
            # Set name if available
            name = info.get('name', '')
            if name:
                parts = name.split(' ', 1)
                user.first_name = parts[0]
                if len(parts) > 1:
                    user.last_name = parts[1]
            user.save()

        # Ensure email_confirmed true for existing user
        if not user.email_confirmed:
            user.email_confirmed = True
            user.save()

        # Also create a server-side session so web clients can use session auth
        try:
            django_login(request, user)
        except Exception:
            # Ignore session failures for token-only clients
            pass

        # Create or get auth token
        token_obj, _ = Token.objects.get_or_create(user=user)

        return Response({'token': token_obj.key, 'user': UserProfileSerializer(user).data}, status=status.HTTP_200_OK)


class RegisterAPIView(APIView):
    """API endpoint to register a new user via DRF.

    Creates an inactive user and sends a confirmation email. Returns 201 with
    instructions to check the user's email.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = None
        try:
            from .serializers import UserSerializer
            serializer = UserSerializer(data=request.data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            user = serializer.save()
            # serializer.create already tries to send confirmation; ensure we also send here
            try:
                send_confirmation_email(request, user)
            except Exception:
                pass

            return Response({'message': 'User registered. Please check your email to confirm the account.'}, status=status.HTTP_201_CREATED)
        except Exception as e:
            errors = getattr(serializer, 'errors', None)
            return Response({'error': str(e), 'details': errors}, status=status.HTTP_400_BAD_REQUEST)


class RecalculateMacrosHelper:
    """Helper to recalculate macro targets when user metrics change."""
    
    def __init__(self, user):
        self.user = user
    
    def execute(self):
        """Recalculate and update macro targets."""
        if not all([self.user.current_weight_kg, self.user.height_cm, self.user.age]):
            return  # Skip if incomplete
        
        result = MacroCalculator.calculate_full_profile(
            weight_kg=float(self.user.current_weight_kg),
            height_cm=float(self.user.height_cm),
            age=self.user.age,
            gender=getattr(self.user, 'gender', 'male'),
            activity_level=self.user.activity_level or 'moderate',
            goal=self.user.primary_goal or 'maintain',
            diet_type=getattr(self.user, 'diet_type', 'omnivore'),
        )
        
        self.user.target_calories = result['daily_calories']
        self.user.target_protein_g = result['daily_protein_g']
        self.user.target_carbs_g = result['daily_carbs_g']
        self.user.target_fat_g = result['daily_fat_g']
