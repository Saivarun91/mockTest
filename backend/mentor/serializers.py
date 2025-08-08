from rest_framework import serializers
from .models import Mentor


class MentorSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user = serializers.CharField()
    bio = serializers.CharField(required=False)
    expertise = serializers.ListField(
        child=serializers.CharField(), required=False)
    experience = serializers.IntegerField(required=False)
    students_taught = serializers.IntegerField(read_only=True)
    courses = serializers.ListField(
        child=serializers.CharField(), read_only=True)

    def to_representation(self, obj):
        return {
            "id": str(obj.id),
            "user": str(obj.user.id),
            "name": obj.user.name,
            "email": obj.user.email,
            "bio": obj.bio,
            "expertise": obj.expertise,
            "experience": obj.experience,
            "students_taught": obj.students_taught,
            "courses": [str(c.id) for c in obj.courses],
        }
