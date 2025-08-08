from mongoengine import (
    Document, StringField, IntField, FloatField,
    BooleanField, ListField, DictField, ReferenceField
)


class Course(Document):
    slug = StringField(required=True, unique=True)
    title = StringField(required=True)
    description = StringField()
    questions = StringField()
    duration = StringField()
    category = StringField()

    new = BooleanField(default=True)

    lastUpdated = StringField()

    students = ListField(ReferenceField('User'))
    enrolled_count = IntField(default=0)
    features = ListField(StringField())
    syllabus = ListField(DictField())
    plans = ListField(DictField())
    faqs = ListField(DictField())

    # Ratings summary
    avgRating = FloatField(default=0.0)
    totalRating = IntField(default=0)
    ratingCount = IntField(default=0)
    price = FloatField(required=True, default=0.0)

    meta = {'collection': 'courses'}
