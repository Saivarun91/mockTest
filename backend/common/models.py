from django.db import models
from mongoengine import Document, StringField, ReferenceField, DateTimeField, ListField, ObjectIdField
from datetime import datetime
from bson import ObjectId
from users.models import User
from courses.models import Course


# Temporarily disabled chat system
# class ChatRoom(Document):
#     _id = ObjectIdField(default=ObjectId, primary_key=True)
#     course = ReferenceField(Course, required=True)
#     student = ReferenceField(User, required=True)
#     mentor = ReferenceField(User, required=True)
#     created_at = DateTimeField(default=datetime.utcnow)
#     is_active = StringField(default='active')
#     
#     meta = {'collection': 'chat_rooms'}


# class Message(Document):
#     _id = ObjectIdField(default=ObjectId, primary_key=True)
#     chat_room = ReferenceField(ChatRoom, required=True)
#     sender = ReferenceField(User, required=True)
#     receiver = ReferenceField(User, required=True)
#     message_text = StringField(required=True)
#     message_type = StringField(choices=['text', 'file', 'image'], default='text')
#     file_url = StringField()
#     is_read = StringField(default='unread')
#     created_at = DateTimeField(default=datetime.utcnow)
#     
#     meta = {'collection': 'messages'}
