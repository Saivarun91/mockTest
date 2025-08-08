from django.urls import path
from exams.views import (
    create_question,
    upload_questions_csv,
    create_exam,
    get_questions,
    start_test,
    submit_test,
    get_test_results
)

urlpatterns = [
    path('questions/create/', create_question, name='create-question'),
    path('questions/upload-csv/', upload_questions_csv, name='upload-questions-csv'),
    path('questions/', get_questions, name='get-questions'),
    path('create/', create_exam, name='create-exam'),
    path('start/<str:exam_id>/', start_test, name='start-test'),
    path('submit/<str:test_attempt_id>/', submit_test, name='submit-test'),
    path('results/', get_test_results, name='get-test-results'),
]
