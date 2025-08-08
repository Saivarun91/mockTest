from django.urls import path
from .views import (
    create_course,
    update_course,
    delete_course,
    get_all_courses,
    get_course_by_id,
    admin_stats,
    recent_enrollments,
    admin_students
)

urlpatterns = [
    path('create/', create_course, name='create-course'),
    path('update/<str:slug>/', update_course, name='update-course'),
    path('delete/<str:slug>/', delete_course, name='delete-course'),
    path('', get_all_courses, name='get-all-courses'),
    path('<str:id>/', get_course_by_id, name='get-course-by-id'),
    
    # Admin Dashboard endpoints
    path('admin/stats/', admin_stats, name='admin-stats'),
    path('admin/recent-enrollments/', recent_enrollments, name='recent-enrollments'),
    path('admin/students/', admin_students, name='admin-students'),
]
