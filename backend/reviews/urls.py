from django.urls import path
from .views import post_review, get_reviews_for_course

urlpatterns = [
    path('<str:id>/', get_reviews_for_course, name='get-reviews'),
    path('<str:id>/add/', post_review, name='post-review'),
]
