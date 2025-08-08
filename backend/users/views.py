import jwt
import datetime
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import User, Admin
import json
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from common.middleware import authenticate, restrict

SECRET_KEY = settings.SECRET_KEY


def generate_jwt(payload):
    payload['exp'] = datetime.datetime.utcnow() + datetime.timedelta(days=1)
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        try:
            data = request.data
            name = data.get('name')
            email = data.get('email')
            password = data.get('password')
            role = data.get('role', 'student')

            if not all([name, email, password]):
                return Response({"error": "Name, email, and password are required."}, status=400)

            # Only allow student registration for now
            if role != 'student':
                return Response({"error": "Only student registration is allowed."}, status=400)

            # Check if user already exists
            if User.objects(email=email).first():
                return Response({"error": "User with this email already exists."}, status=400)

            # Create user
            user = User(
                name=name,
                email=email,
                role=role
            )
            user.set_password(password)
            user.save()

            # Generate token
            token = generate_jwt({"id": str(user.id), "role": user.role})

            return Response({
                "message": f"{role.capitalize()} registered successfully",
                "token": token,
                "user": {
                    "id": str(user.id),
                    "name": user.name,
                    "email": user.email,
                    "role": user.role
                }
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=400)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        role = request.data.get("role", "student")

        if not email or not password:
            return Response({"error": "Email and password are required."}, status=400)

        # Try to find user by role
        if role == 'admin':
            user = Admin.objects(email=email).first()
        else:
            user = User.objects(email=email, role=role).first()

        if user and user.check_password(password):
            token = generate_jwt({"id": str(user.id), "role": user.role})
            return Response({
                "token": token, 
                "role": user.role,
                "user": {
                    "id": str(user.id),
                    "name": user.name,
                    "email": user.email,
                    "role": user.role
                }
            })

        return Response({"error": "Invalid credentials or role."}, status=401)


class UserProfileView(APIView):
    @authenticate
    def get(self, request):
        try:
            user_id = request.user.get('id')
            user = User.objects.get(id=user_id)
            
            return Response({
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "enrolled_courses": [str(course.id) for course in user.enrolled_courses]
            })
            
        except Exception as e:
            return Response({"error": str(e)}, status=400)
