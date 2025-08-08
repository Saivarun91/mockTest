from mongoengine import (
    Document, StringField, IntField, ListField, ReferenceField, DictField, DateTimeField,
    FloatField, BooleanField, ObjectIdField
)
from datetime import datetime
from courses.models import Course
from users.models import User
from bson import ObjectId


class Question(Document):
    _id = ObjectIdField(default=ObjectId, primary_key=True)
    course = ReferenceField(Course, required=True)
    question_text = StringField(required=True)
    question_type = StringField(choices=['MCQ', 'SINGLE', 'TRUE_FALSE'], required=True)
    options = ListField(StringField())
    correct_answers = ListField(IntField())  # index positions of correct options
    marks = IntField(default=1)
    explanation = StringField()
    difficulty = StringField(choices=['easy', 'medium', 'hard'], default='medium')
    tags = ListField(StringField())
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {'collection': 'questions'}


class Exam(Document):
    course = ReferenceField(Course, required=True)
    title = StringField(required=True)
    description = StringField()
    duration = IntField(required=True)  # in minutes
    total_marks = IntField(default=0)
    questions_per_test = IntField(required=True)  # number of questions to generate per test
    passing_score = FloatField(default=60.0)  # percentage
    is_active = BooleanField(default=True)
    
    # Question selection criteria
    easy_questions_percentage = IntField(default=30)
    medium_questions_percentage = IntField(default=50)
    hard_questions_percentage = IntField(default=20)
    
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)

    meta = {'collection': 'exams'}


class TestAttempt(Document):
    _id = ObjectIdField(default=ObjectId, primary_key=True)
    user = ReferenceField(User, required=True)
    exam = ReferenceField(Exam, required=True)
    course = ReferenceField(Course, required=True)
    
    # Generated questions for this attempt
    questions = ListField(DictField())
    user_answers = ListField(DictField())  # Store user's answers
    score = FloatField(default=0)
    total_marks = IntField(default=0)
    percentage = FloatField(default=0)
    passed = BooleanField(default=False)
    
    start_time = DateTimeField(default=datetime.utcnow)
    end_time = DateTimeField()
    duration_taken = IntField()  # in minutes
    
    is_completed = BooleanField(default=False)
    created_at = DateTimeField(default=datetime.utcnow)
    
    meta = {'collection': 'test_attempts'}


class QuestionBank(Document):
    _id = ObjectIdField(default=ObjectId, primary_key=True)
    course = ReferenceField(Course, required=True)
    name = StringField(required=True)
    description = StringField()
    questions = ListField(ReferenceField(Question))
    total_questions = IntField(default=0)
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {'collection': 'question_banks'}
