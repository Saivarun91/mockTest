from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from bson import ObjectId

from .models import Mentor
from users.models import User
from courses.models import Course
from .serializers import MentorSerializer

from common.middleware import authenticate, restrict


# GET all mentors / POST create mentor
class MentorListView(APIView):
    @authenticate
    def get(self, request):
        mentors = Mentor.objects()
        serializer = MentorSerializer(mentors, many=True)
        return Response(serializer.data, status=200)

    @authenticate
    @restrict(['admin'])
    def post(self, request):
        serializer = MentorSerializer(data=request.data)
        if serializer.is_valid():
            user_id = serializer.validated_data.get("user")
            user = User.objects.get(id=ObjectId(user_id))
            if user.role != "mentor":
                return Response({"error": "User is not a mentor"}, status=400)

            mentor = Mentor(**serializer.validated_data)
            mentor.user = user
            mentor.save()
            return Response({"message": "Mentor created", "id": str(mentor.id)}, status=201)

        return Response(serializer.errors, status=400)


# GET, PUT, DELETE mentor by ID
class MentorDetailView(APIView):
    @authenticate
    def get(self, request, mentor_id):
        try:
            mentor = Mentor.objects.get(id=ObjectId(mentor_id))
            serializer = MentorSerializer(mentor)
            return Response(serializer.data)
        except Mentor.DoesNotExist:
            return Response({"error": "Mentor not found"}, status=404)

    @authenticate
    @restrict(['admin', 'mentor'])
    def put(self, request, mentor_id):
        try:
            mentor = Mentor.objects.get(id=ObjectId(mentor_id))
            data = request.data

            mentor.bio = data.get("bio", mentor.bio)
            mentor.expertise = data.get("expertise", mentor.expertise)
            mentor.experience = data.get("experience", mentor.experience)
            mentor.save()

            return Response({"message": "Mentor updated"})
        except Mentor.DoesNotExist:
            return Response({"error": "Mentor not found"}, status=404)

    @authenticate
    @restrict(['admin'])
    def delete(self, request, mentor_id):
        try:
            mentor = Mentor.objects.get(id=ObjectId(mentor_id))
            mentor.delete()
            return Response({"message": "Mentor deleted"})
        except Mentor.DoesNotExist:
            return Response({"error": "Mentor not found"}, status=404)
