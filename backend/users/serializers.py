from rest_framework import serializers
from .models import User, Admin
from mentor.models import Mentor


class RegisterSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=['user', 'admin', 'mentor'])

    bio = serializers.CharField(required=False, allow_blank=True)
    expertise = serializers.ListField(
        child=serializers.CharField(), required=False)
    experience = serializers.IntegerField(required=False)
    image = serializers.CharField(required=False)

    def create(self, validated_data):
        role = validated_data.pop("role")
        password = validated_data.pop("password")

        if role == "admin":
            if Admin.objects(email=validated_data["email"]).first():
                raise serializers.ValidationError("Admin already exists.")
            admin = Admin(**validated_data)
            admin.set_password(password)
            admin.save()
            return {"role": "admin", "data": admin}

        if role == "mentor":
            if Mentor.objects(email=validated_data["email"]).first():
                raise serializers.ValidationError("Mentor already exists.")
            mentor = Mentor(**validated_data)
            mentor.set_password(password)
            mentor.save()
            return {"role": "mentor", "data": mentor}

        # Default: user
        if User.objects(email=validated_data["email"]).first():
            raise serializers.ValidationError("User already exists.")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return {"role": "user", "data": user}
