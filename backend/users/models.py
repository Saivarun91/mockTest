import mongoengine as me
from bson import ObjectId
from django.contrib.auth.hashers import make_password, check_password
from datetime import datetime


class User(me.Document):
    _id = me.ObjectIdField(default=ObjectId, primary_key=True)
    name = me.StringField(required=True, max_length=100)
    email = me.EmailField(required=True, unique=True)
    password = me.StringField(required=True)
    role = me.StringField(required=True, choices=['student', 'admin'], default='student')
    is_active = me.BooleanField(default=True)
    created_at = me.DateTimeField(default=datetime.utcnow)
    updated_at = me.DateTimeField(default=datetime.utcnow)
    
    # Student-specific fields
    enrolled_courses = me.ListField(me.ReferenceField('Course'))
    completed_tests = me.ListField(me.ReferenceField('TestAttempt'))
    
    meta = {'collection': 'users'}

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)


class Admin(me.Document):
    _id = me.ObjectIdField(default=ObjectId, primary_key=True)
    name = me.StringField(required=True, max_length=100)
    email = me.EmailField(required=True, unique=True)
    password = me.StringField(required=True)
    role = me.StringField(default='admin')
    is_active = me.BooleanField(default=True)
    created_at = me.DateTimeField(default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)


# Temporarily disabled mentor request system
# class MentorRequest(me.Document):
#     _id = me.ObjectIdField(default=ObjectId, primary_key=True)
#     user = me.ReferenceField(User, required=True)
#     name = me.StringField(required=True)
#     email = me.EmailField(required=True)
#     bio = me.StringField(required=True)
#     expertise = me.ListField(me.StringField(), required=True)
#     experience = me.IntField(required=True)
#     resume_url = me.StringField()
#     status = me.StringField(choices=['pending', 'approved', 'rejected'], default='pending')
#     created_at = me.DateTimeField(default=datetime.utcnow)
#     reviewed_at = me.DateTimeField()
#     reviewed_by = me.ReferenceField(Admin)
#     
#     meta = {'collection': 'mentor_requests'}
