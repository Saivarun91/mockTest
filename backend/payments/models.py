from mongoengine import Document, StringField, ReferenceField, FloatField, DateTimeField, ObjectIdField, BooleanField, ListField
from datetime import datetime
from bson import ObjectId
from users.models import User
from courses.models import Course


class Payment(Document):
    _id = ObjectIdField(default=ObjectId, primary_key=True)
    user = ReferenceField(User, required=True)
    course = ReferenceField(Course, required=True)
    
    # Razorpay details
    razorpay_order_id = StringField(required=True)
    razorpay_payment_id = StringField()
    razorpay_signature = StringField()
    
    amount = FloatField(required=True)
    currency = StringField(default='INR')
    status = StringField(choices=['pending', 'completed', 'failed', 'refunded'], default='pending')
    
    payment_method = StringField(default='razorpay')
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    meta = {'collection': 'payments'}


class Enrollment(Document):
    _id = ObjectIdField(default=ObjectId, primary_key=True)
    user = ReferenceField(User, required=True)
    course = ReferenceField(Course, required=True)
    payment = ReferenceField(Payment)
    
    enrolled_at = DateTimeField(default=datetime.utcnow)
    expires_at = DateTimeField()  # For time-limited access
    is_active = BooleanField(default=True)
    
    # Progress tracking
    completed_lessons = ListField(StringField())
    current_lesson = StringField()
    progress_percentage = FloatField(default=0)
    
    meta = {'collection': 'enrollments'}
