import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from common.middleware import authenticate, restrict
from .models import Course
from users.models import User
from payments.models import Payment, Enrollment
from exams.models import TestAttempt
from bson import ObjectId
from datetime import datetime, timedelta
from django.db.models import Sum


@csrf_exempt
@authenticate
@restrict(['admin'])
def create_course(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Validate required fields
            required_fields = ['slug', 'title', 'category', 'price']
            for field in required_fields:
                if field not in data or not data[field]:
                    return JsonResponse({"success": False, "message": f"{field} is required"}, status=400)
            
            # Check if course with same slug already exists
            if Course.objects.filter(slug=data['slug']).first():
                return JsonResponse({"success": False, "message": "Course with this slug already exists"}, status=400)
            
            # Convert price to float
            try:
                price = float(data['price'])
            except (ValueError, TypeError):
                return JsonResponse({"success": False, "message": "Price must be a valid number"}, status=400)
            
            course = Course(
                slug=data['slug'],
                title=data['title'],
                description=data.get('description', ''),
                questions=data.get('questions', ''),
                duration=data.get('duration', ''),
                category=data['category'],
                price=price,
                features=data.get('features', []),
                new=data.get('new', True),
                lastUpdated=data.get('lastUpdated', datetime.utcnow().isoformat())
            )
            course.save()
            
            return JsonResponse({'success': True, 'message': 'Course created successfully', 'course_id': str(course.id)})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
@restrict(['admin'])
def update_course(request, slug):
    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            course = Course.objects.get(slug=slug)
            
            # Update fields
            if 'title' in data:
                course.title = data['title']
            if 'description' in data:
                course.description = data['description']
            if 'questions' in data:
                course.questions = data['questions']
            if 'duration' in data:
                course.duration = data['duration']
            if 'category' in data:
                course.category = data['category']
            if 'price' in data:
                course.price = float(data['price'])
            if 'features' in data:
                course.features = data['features']
            if 'new' in data:
                course.new = data['new']
            
            course.lastUpdated = datetime.utcnow().isoformat()
            course.save()
            
            return JsonResponse({'success': True, 'message': 'Course updated successfully'})
        except Course.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Course not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
@restrict(['admin'])
def delete_course(request, slug):
    if request.method == 'DELETE':
        try:
            course = Course.objects.get(slug=slug)
            course.delete()
            
            return JsonResponse({'success': True, 'message': 'Course deleted successfully'})
        except Course.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Course not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


def get_all_courses(request):
    try:
        courses = Course.objects.all()
        course_list = []
        
        for course in courses:
            course_list.append({
                'id': str(course.id),
                'slug': course.slug,
                'title': course.title,
                'description': course.description,
                'questions': course.questions,
                'duration': course.duration,
                'category': course.category,
                'price': course.price,
                'avgRating': course.avgRating,
                'ratingCount': course.ratingCount,
                'enrolled_count': course.enrolled_count,
               
            })
        
        return JsonResponse({'success': True, 'courses': course_list})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
def get_course_by_id(request, id):
    try:
        course = Course.objects.get(id=ObjectId(id))
        
        course_data = {
            'id': str(course.id),
            'slug': course.slug,
            'title': course.title,
            'description': course.description,
            'questions': course.questions,
            'duration': course.duration,
            'category': course.category,
            'price': course.price,
            'avgRating': course.avgRating,
            'ratingCount': course.ratingCount,
            'features': course.features
        }
        
        return JsonResponse({'success': True, 'data': course_data})
    except Course.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Course not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


# Admin Dashboard Endpoints
@csrf_exempt
@authenticate
@restrict(['admin'])
def admin_stats(request):
    if request.method == 'GET':
        try:
            # Get total students
            total_students = User.objects.filter(role='student').count()
            
            # Get total courses
            total_courses = Course.objects.count()
            
            # Get total tests completed
            total_tests = TestAttempt.objects.filter(is_completed=True).count()
            
            # Get total revenue
            total_revenue = Payment.objects.filter(status='completed').aggregate(
                total=Sum('amount')
            )['total'] or 0
            
            return JsonResponse({
                'success': True,
                'totalStudents': total_students,
                'totalCourses': total_courses,
                'totalTests': total_tests,
                'totalRevenue': total_revenue
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
@restrict(['admin'])
def recent_enrollments(request):
    if request.method == 'GET':
        try:
            # Get recent enrollments (last 10)
            recent_enrollments = Enrollment.objects.filter(
                is_active=True
            ).order_by('-enrolled_at')[:10]
            
            enrollment_list = []
            for enrollment in recent_enrollments:
                enrollment_list.append({
                    'student_name': enrollment.user.name,
                    'course_title': enrollment.course.title,
                    'enrolled_at': enrollment.enrolled_at.isoformat(),
                    'amount': enrollment.payment.amount if enrollment.payment else 0
                })
            
            return JsonResponse({
                'success': True,
                'enrollments': enrollment_list
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
@restrict(['admin'])
def admin_students(request):
    if request.method == 'GET':
        try:
            students = User.objects.filter(role='student')
            student_list = []
            
            for student in students:
                # Calculate average score
                completed_tests = TestAttempt.objects.filter(
                    user=student,
                    is_completed=True
                )
                
                total_score = sum(test.percentage for test in completed_tests)
                average_score = total_score / len(completed_tests) if completed_tests else 0
                
                student_list.append({
                    'id': str(student.id),
                    'name': student.name,
                    'email': student.email,
                    'enrolled_courses': [str(course.id) for course in student.enrolled_courses],
                    'completed_tests': len(student.completed_tests),
                    'average_score': round(average_score, 2),
                    'created_at': student.created_at.isoformat()
                })
            
            return JsonResponse({
                'success': True,
                'students': student_list
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
