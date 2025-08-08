from mongoengine import Document, ReferenceField, IntField, ListField, DictField, DateTimeField
from datetime import datetime
from users.models import User
from exams.models import Exam


class Result(Document):
    student = ReferenceField(User, required=True)
    exam = ReferenceField(Exam, required=True)

    score = IntField(default=0)
    correct_answers = IntField(default=0)
    wrong_answers = IntField(default=0)
    total_questions = IntField(default=0)

    answers = ListField(DictField())
    time_taken = IntField(default=0)
    attempted_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'results'}
