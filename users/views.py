from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import UserSerializer, UserProfileSerializer
from .models import User, UserProfile
from django.db import IntegrityError

class RegisterView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = []

    def post(self, request, *args, **kwargs):
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            return Response({
                "status": "success",
                "message": "User registered successfully",
                "user": serializer.data
            }, status=status.HTTP_201_CREATED)
        except IntegrityError as e:
            if 'email' in str(e).lower():
                return Response({
                    "error": "This email is already registered. Please sign in or use a different email."
                }, status=status.HTTP_400_BAD_REQUEST)
            elif 'username' in str(e).lower():
                return Response({
                    "error": "This username is already taken. Please choose a different username."
                }, status=status.HTTP_400_BAD_REQUEST)
            return Response({"error": "Registration failed. Please try again."}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = []

    def get_object(self):
        if self.request.user.is_authenticated:
            try:
                return self.request.user.userprofile
            except UserProfile.DoesNotExist:
                return UserProfile.objects.create(user=self.request.user)
        return None

    def get(self, request, *args, **kwargs):
        try:
            if not request.user.is_authenticated:
                # Return all profiles
                profiles = UserProfile.objects.all()
                return Response({
                    "status": "success",
                    "count": profiles.count(),
                    "data": UserProfileSerializer(profiles, many=True).data
                }, status=status.HTTP_200_OK)
            
            obj = self.get_object()
            if obj:
                serializer = self.get_serializer(obj)
                return Response({
                    "status": "success",
                    "data": serializer.data
                }, status=status.HTTP_200_OK)
            return Response({"error": "Profile not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            obj = self.get_object()
            serializer = self.get_serializer(obj, data=request.data, partial=False)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({
                "status": "success",
                "message": "Profile updated",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            obj = self.get_object()
            serializer = self.get_serializer(obj, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response({
                "status": "success",
                "message": "Profile updated",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)