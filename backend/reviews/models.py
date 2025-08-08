from mongoengine import Document, StringField, IntField, ReferenceField, DateTimeField, CASCADE

from datetime import datetime
from courses.models import Course


class Review(Document):
    course = ReferenceField(Course, reverse_delete_rule=CASCADE)
    userId = StringField(required=True)
    rating = IntField(required=True, min_value=0, max_value=5)
    comment = StringField()
    createdAt = DateTimeField(default=datetime.utcnow)
