"""User Profile API - profile, onboarding, macros, and auth helpers."""

import json
import urllib.parse
import urllib.request

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth import login as django_login
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from nutrition.services.macro_calculator import MacroCalculator
from .utils import send_confirmation_email, verify_email_token

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "height_cm", "current_weight_kg", "target_weight_kg", "age", "gender",
            "activity_level", "cooking_skill",
            "primary_goal", "diet_type",
            "allergies", "disliked_ingredients", "favorite_foods", "preferred_cuisine_regions",
            "meal_count_per_day", "budget_level", "budget_per_day_npr",
            "target_calories", "target_protein_g", "target_carbs_g", "target_fat_g",
            "is_setup_complete", "preferences_updated_at",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "is_setup_complete"]


class OnboardingSerializer(serializers.Serializer):
    height_cm = serializers.DecimalField(max_digits=5, decimal_places=2, required=True)
    current_weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2, required=True)
    age = serializers.IntegerField(required=True, min_value=13, max_value=120)
    gender = serializers.ChoiceField(choices=["male", "female", "other"], required=True)
    activity_level = serializers.ChoiceField(choices=["sedentary", "light", "moderate", "active", "very_active"], required=True)
    primary_goal = serializers.ChoiceField(choices=["lose_weight", "gain_muscle", "maintain", "improve_health"], required=True)
    target_weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2, required=False, allow_null=True)
    diet_type = serializers.ChoiceField(
        choices=["omnivore", "vegetarian", "vegan", "pescatarian", "hindu", "muslim", "keto", "paleo", "gluten_free", "dairy_free"],
        required=True,
    )
    allergies = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    disliked_ingredients = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    favorite_foods = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_cuisine_regions = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    budget_level = serializers.ChoiceField(choices=["low", "medium", "high"], required=True)
    budget_per_day_npr = serializers.DecimalField(max_digits=8, decimal_places=2, required=False, allow_null=True)
    cooking_skill = serializers.ChoiceField(choices=["beginner", "intermediate", "advanced"], required=True)
    meal_count_per_day = serializers.IntegerField(required=True, min_value=1, max_value=6)


class MacroTargetsSerializer(serializers.Serializer):
    daily_calories = serializers.IntegerField()
    daily_protein_g = serializers.IntegerField()
    daily_carbs_g = serializers.IntegerField()
    daily_fat_g = serializers.IntegerField()
    bmr = serializers.IntegerField()
    tdee = serializers.IntegerField()


class RecalculateMacrosHelper:
    def __init__(self, user):
        self.user = user

    def execute(self):
        if not all([self.user.current_weight_kg, self.user.height_cm, self.user.age]):
            return
        result = MacroCalculator.calculate_full_profile(
            weight_kg=float(self.user.current_weight_kg),
            height_cm=float(self.user.height_cm),
            age=self.user.age,
            gender=getattr(self.user, "gender", "male"),
            activity_level=self.user.activity_level or "moderate",
            goal=self.user.primary_goal or "maintain",
            diet_type=getattr(self.user, "diet_type", "omnivore"),
        )
        self.user.target_calories = result["daily_calories"]
        self.user.target_protein_g = result["daily_protein_g"]
        self.user.target_carbs_g = result["daily_carbs_g"]
        self.user.target_fat_g = result["daily_fat_g"]


class UserProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)

    def put(self, request):
        return self._update(request, partial=False)

    def patch(self, request):
        return self._update(request, partial=True)

    def _update(self, request, partial):
        user = request.user
        serializer = UserProfileSerializer(data=request.data, partial=partial)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        if any(k in serializer.validated_data for k in ["current_weight_kg", "height_cm", "age", "activity_level", "primary_goal"]):
            RecalculateMacrosHelper(user).execute()
        user.preferences_updated_at = timezone.now()
        user.save()
        return Response(UserProfileSerializer(user).data, status=status.HTTP_200_OK)


class OnboardAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = OnboardingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        user = request.user
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        RecalculateMacrosHelper(user).execute()
        user.is_setup_complete = True
        user.preferences_updated_at = timezone.now()
        user.save()
        return Response({"profile": UserProfileSerializer(user).data, "message": "Onboarding completed successfully!"}, status=status.HTTP_201_CREATED)


class CalculateMacrosAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        required_fields = ["height_cm", "current_weight_kg", "age", "activity_level", "primary_goal"]
        data = request.data if request.data else {
            "height_cm": request.user.height_cm,
            "current_weight_kg": request.user.current_weight_kg,
            "age": request.user.age,
            "gender": getattr(request.user, "gender", "male"),
            "activity_level": request.user.activity_level or "moderate",
            "primary_goal": request.user.primary_goal or "maintain",
            "diet_type": getattr(request.user, "diet_type", "omnivore"),
        }
        missing = [f for f in required_fields if not data.get(f)]
        if missing:
            return Response({"error": f"Missing required fields: {', '.join(missing)}"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            result = MacroCalculator.calculate_full_profile(
                weight_kg=float(data["current_weight_kg"]),
                height_cm=float(data["height_cm"]),
                age=int(data["age"]),
                gender=data.get("gender", "male"),
                activity_level=data["activity_level"],
                goal=data["primary_goal"],
                diet_type=data.get("diet_type", "omnivore"),
            )
            return Response(MacroTargetsSerializer(result).data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": f"Macro calculation failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)


class ValidatePreferencesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        from recipes.services import RecipeFilter

        user = request.user
        for field in ["diet_type", "allergies", "disliked_ingredients", "preferred_cuisine_regions"]:
            if field in request.data:
                setattr(user, field, request.data[field])
        is_valid, available_count, message = RecipeFilter.validate_preferences(user)
        return Response({"is_valid": is_valid, "available_recipes": available_count, "message": message}, status=status.HTTP_200_OK)


class EmailConfirmAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return self._confirm(request.GET.get("token"))

    def post(self, request):
        return self._confirm(request.data.get("token"))

    def _confirm(self, token):
        if not token:
            return Response({"error": "Missing token"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            payload = verify_email_token(token)
            user = get_object_or_404(User, id=payload.get("user_id"))
            user.is_active = True
            user.email_confirmed = True
            user.save()
            return Response({"status": "confirmed", "email": user.email}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": f"Invalid or expired token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)


class GoogleSignInAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        id_token = request.data.get("id_token")
        if not id_token:
            return Response({"error": "Missing id_token"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            params = urllib.parse.urlencode({"id_token": id_token})
            with urllib.request.urlopen(f"https://oauth2.googleapis.com/tokeninfo?{params}", timeout=5) as resp:
                info = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            return Response({"error": f"Failed to verify Google token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        email = info.get("email")
        email_verified = info.get("email_verified") in ("true", True)
        if not email or not email_verified:
            return Response({"error": "Google account email not verified"}, status=status.HTTP_400_BAD_REQUEST)

        configured_aud = getattr(settings, "GOOGLE_CLIENT_ID", "")
        aud = info.get("aud")
        if configured_aud:
            aud_ok = configured_aud in aud if isinstance(aud, (list, tuple)) else str(aud) == str(configured_aud)
            if not aud_ok:
                return Response({"error": "Token audience does not match application client id"}, status=status.HTTP_400_BAD_REQUEST)

        if info.get("iss") not in (None, "https://accounts.google.com", "accounts.google.com"):
            return Response({"error": "Invalid token issuer"}, status=status.HTTP_400_BAD_REQUEST)

        user = self._get_or_create_social_user(email)
        try:
            django_login(request, user)
        except Exception:
            pass
        token_obj, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token_obj.key, "user": UserProfileSerializer(user).data}, status=status.HTTP_200_OK)

    def _get_or_create_social_user(self, email):
        username = email.split("@")[0]
        user, created = User.objects.get_or_create(email=email, defaults={"username": username})
        if created:
            user.is_active = True
            user.email_confirmed = True
            user.set_unusable_password()
            user.save()
        elif not user.email_confirmed:
            user.email_confirmed = True
            user.save()
        return user


class FacebookSignInAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        access_token = request.data.get("access_token")
        if not access_token:
            return Response({"error": "Missing access_token"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            params = urllib.parse.urlencode({"access_token": access_token, "fields": "id,email,name,picture"})
            with urllib.request.urlopen(f"https://graph.facebook.com/me?{params}", timeout=5) as resp:
                info = json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            return Response({"error": f"Failed to verify Facebook token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        if "error" in info:
            return Response({"error": f"Facebook API error: {info.get('error', {}).get('message', 'Unknown error')}"}, status=status.HTTP_400_BAD_REQUEST)
        email = info.get("email")
        if not email:
            return Response({"error": "Facebook account email not accessible"}, status=status.HTTP_400_BAD_REQUEST)
        username = email.split("@")[0]
        user, created = User.objects.get_or_create(email=email, defaults={"username": username})
        if created:
            user.is_active = True
            user.email_confirmed = True
            user.set_unusable_password()
            name = (info.get("name") or "").strip()
            if name:
                parts = name.split(" ", 1)
                user.first_name = parts[0]
                if len(parts) > 1:
                    user.last_name = parts[1]
            user.save()
        elif not user.email_confirmed:
            user.email_confirmed = True
            user.save()
        try:
            django_login(request, user)
        except Exception:
            pass
        token_obj, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token_obj.key, "user": UserProfileSerializer(user).data}, status=status.HTTP_200_OK)


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        from .serializers import UserSerializer

        serializer = UserSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response({"error": "Validation failed", "details": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        try:
            send_confirmation_email(request, user)
        except Exception:
            pass
        return Response({"message": "User registered. Please check your email to confirm the account."}, status=status.HTTP_201_CREATED)
