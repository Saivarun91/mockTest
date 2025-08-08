# mentor/models.py
import mongoengine as me
from users.models import User
from courses.models import Course  # adjust this import if needed
from datetime import datetime
from django.contrib.auth.hashers import make_password, check_password


class Mentor(me.Document):

    name = me.StringField(required=True, max_length=100)
    email = me.EmailField(required=True, unique=True)
    password = me.StringField(required=True)

    bio = me.StringField()
    expertise = me.ListField(me.StringField())
    experience = me.IntField()
    image = me.StringField()
    courses = me.ListField(me.ReferenceField(
        'Course'))  # 👈 courses mentor teaches
    # 👈 unique students they mentored
    students = me.ListField(me.ReferenceField('User'))

    students_taught = me.IntField(default=0)  # cached count
    meta = {'collection': 'mentors'}

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)
