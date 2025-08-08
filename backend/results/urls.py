from django.urls import path
from .views import get_student_results, review_exam

urlpatterns = [
    path('history/', get_student_results, name='get-student-results'),
    path('review/<str:result_id>/', review_exam, name='review-exam'),
]
