import json
import random
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from common.middleware import authenticate, restrict
from .models import Exam, Question, TestAttempt, QuestionBank
from courses.models import Course
from users.models import User
from bson import ObjectId
from datetime import datetime


@csrf_exempt
@authenticate
@restrict(['admin'])
def create_question(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            required_fields = ["course_id", "question_text", "question_type", "options", "correct_answers"]
            for field in required_fields:
                if field not in data:
                    return JsonResponse({"success": False, "message": f"{field} is required"}, status=400)

            # Validate course_id
            if not ObjectId.is_valid(data['course_id']):
                return JsonResponse({"success": False, "message": "Invalid course ID"}, status=400)

            course = Course.objects.get(id=ObjectId(data['course_id']))

            # Validate options
            if not data['options'] or len(data['options']) < 2:
                return JsonResponse({"success": False, "message": "At least 2 options are required"}, status=400)

            # Validate correct_answers
            if not data['correct_answers'] or len(data['correct_answers']) == 0:
                return JsonResponse({"success": False, "message": "At least one correct answer is required"}, status=400)

            # Validate that correct_answers indices are within options range
            max_index = len(data['options']) - 1
            for answer in data['correct_answers']:
                if answer < 0 or answer > max_index:
                    return JsonResponse({"success": False, "message": "Invalid correct answer index"}, status=400)

            question = Question(
                course=course,
                question_text=data['question_text'],
                question_type=data['question_type'],
                options=data['options'],
                correct_answers=data['correct_answers'],
                marks=data.get('marks', 1),
                explanation=data.get('explanation', ''),
                difficulty=data.get('difficulty', 'medium'),
                tags=data.get('tags', [])
            )
            question.save()

            return JsonResponse({'success': True, 'message': 'Question created successfully', 'question_id': str(question.id)})
        except Course.DoesNotExist:
            return JsonResponse({"success": False, "message": "Course not found"}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

@csrf_exempt
@authenticate
@restrict(['admin'])
def upload_questions_csv(request):
    if request.method == 'POST':
        try:
            csv_file = request.FILES.get('csv_file')
            course_id = request.POST.get('course_id')

            if not csv_file or not course_id:
                return JsonResponse({"success": False, "message": "CSV file and course_id are required"}, status=400)

            if not ObjectId.is_valid(course_id):
                return JsonResponse({"success": False, "message": "Invalid course ID"}, status=400)

            course = Course.objects.get(id=ObjectId(course_id))

            import csv, io

            csv_data = csv_file.read().decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(csv_data))

            questions_created = 0
            errors = []

            for row_num, row in enumerate(csv_reader, 1):
                try:
                    print(f"Parsing row {row_num}: {row}")
                    # Trim all row values
                    row = {k.strip(): v.strip() for k, v in row.items() if k and v}

                    # Validate required fields
                    for field in ['question_text', 'question_type', 'options', 'correct_answers']:
                        if field not in row or not row[field]:
                            raise ValueError(f"Missing or empty '{field}'")

                    # Parse options
                    options = [opt.strip() for opt in row['options'].split('|') if opt.strip()]
                    if len(options) < 2:
                        raise ValueError("At least 2 options required")

                    # Parse correct answers
                    try:
                        correct_answers = [int(x.strip()) for x in row['correct_answers'].split(',') if x.strip()]
                    except Exception:
                        raise ValueError("correct_answers must be comma-separated integers")

                    max_index = len(options) - 1
                    if any(answer < 0 or answer > max_index for answer in correct_answers):
                        raise ValueError(f"Correct answer index out of range. Max allowed: {max_index}")

                    question = Question(
                        course=course,
                        question_text=row['question_text'],
                        question_type=row['question_type'],
                        options=options,
                        correct_answers=correct_answers,
                        marks=int(row.get('marks', 1)),
                        explanation=row.get('explanation', ''),
                        difficulty=row.get('difficulty', 'medium')
                    )
                    question.save()
                    questions_created += 1

                except Exception as e:
                    error_msg = f"Row {row_num} Error: {str(e)}"
                    print(error_msg)
                    errors.append(error_msg)
                    continue

            return JsonResponse({
                'success': True if questions_created > 0 else False,
                'message': f'{questions_created} question(s) created, {len(errors)} error(s)',
                'errors': errors
            }, status=200 if questions_created > 0 else 400)

        except Course.DoesNotExist:
            return JsonResponse({"success": False, "message": "Course not found"}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

@csrf_exempt
@authenticate
@restrict(['admin'])
def create_exam(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            if not ObjectId.is_valid(data['course_id']):
                return JsonResponse({"success": False, "message": "Invalid course ID"}, status=400)

            course = Course.objects.get(id=ObjectId(data['course_id']))

            exam = Exam(
                course=course,
                title=data['title'],
                description=data.get('description', ''),
                duration=data['duration'],
                questions_per_test=data['questions_per_test'],
                passing_score=data.get('passing_score', 60.0),
                easy_questions_percentage=data.get('easy_questions_percentage', 30),
                medium_questions_percentage=data.get('medium_questions_percentage', 50),
                hard_questions_percentage=data.get('hard_questions_percentage', 20)
            )
            exam.save()

            return JsonResponse({'success': True, 'message': 'Exam created successfully', 'exam_id': str(exam.id)})
        except Course.DoesNotExist:
            return JsonResponse({"success": False, "message": "Course not found"}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
@restrict(['admin'])
def get_questions(request):
    if request.method == 'GET':
        try:
            questions = Question.objects.all()
            question_list = []
            
            for question in questions:
                question_list.append({
                    'id': str(question.id),
                    'question_text': question.question_text,
                    'question_type': question.question_type,
                    'options': question.options,
                    'correct_answers': question.correct_answers,
                    'marks': question.marks,
                    'difficulty': question.difficulty,
                    'course_title': question.course.title,
                    'course_id': str(question.course.id),
                    'explanation': question.explanation,
                    'tags': question.tags,
                    'created_at': question.created_at.isoformat()
                })
            
            return JsonResponse({
                'success': True,
                'questions': question_list
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
def start_test(request, exam_id):
    if request.method == 'POST':
        try:
            if not ObjectId.is_valid(exam_id):
                return JsonResponse({'success': False, 'message': 'Invalid exam ID'}, status=400)

            exam = Exam.objects.get(id=ObjectId(exam_id))
            user = User.objects.get(id=ObjectId(request.user['id']))

            # Check if user is enrolled in the course
            if exam.course not in user.enrolled_courses:
                return JsonResponse({'success': False, 'message': 'You must be enrolled in this course'}, status=403)

            # Generate random questions based on difficulty distribution
            total_questions = exam.questions_per_test
            easy_count = int((exam.easy_questions_percentage / 100) * total_questions)
            medium_count = int((exam.medium_questions_percentage / 100) * total_questions)
            hard_count = total_questions - easy_count - medium_count

            # Get questions by difficulty
            easy_questions = list(Question.objects(course=exam.course, difficulty='easy'))
            medium_questions = list(Question.objects(course=exam.course, difficulty='medium'))
            hard_questions = list(Question.objects(course=exam.course, difficulty='hard'))

            # Randomly select questions
            selected_questions = []
            selected_questions.extend(random.sample(easy_questions, min(easy_count, len(easy_questions))))
            selected_questions.extend(random.sample(medium_questions, min(medium_count, len(medium_questions))))
            selected_questions.extend(random.sample(hard_questions, min(hard_count, len(hard_questions))))

            # If we don't have enough questions, fill with any available
            remaining = total_questions - len(selected_questions)
            if remaining > 0:
                all_questions = list(Question.objects(course=exam.course))
                available = [q for q in all_questions if q not in selected_questions]
                selected_questions.extend(random.sample(available, min(remaining, len(available))))

            # Create test attempt
            test_attempt = TestAttempt(
                user=user,
                exam=exam,
                course=exam.course,
                questions=[{
                    'id': str(q.id),
                    'question_text': q.question_text,
                    'question_type': q.question_type,
                    'options': q.options,
                    'marks': q.marks
                } for q in selected_questions],
                total_marks=sum(q.marks for q in selected_questions)
            )
            test_attempt.save()

            return JsonResponse({
                'success': True,
                'test_attempt_id': str(test_attempt.id),
                'questions': test_attempt.questions,
                'duration': exam.duration,
                'total_marks': test_attempt.total_marks
            })

        except Exam.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Exam not found'}, status=404)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'User not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
def submit_test(request, test_attempt_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_answers = data.get('answers', [])

            if not ObjectId.is_valid(test_attempt_id):
                return JsonResponse({'success': False, 'message': 'Invalid test attempt ID'}, status=400)

            test_attempt = TestAttempt.objects.get(id=ObjectId(test_attempt_id))

            if test_attempt.user.id != ObjectId(request.user['id']):
                return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=403)

            if test_attempt.is_completed:
                return JsonResponse({'success': False, 'message': 'Test already completed'}, status=400)

            # Calculate score
            score = 0
            for i, answer in enumerate(user_answers):
                if i < len(test_attempt.questions):
                    question_data = test_attempt.questions[i]
                    question = Question.objects.get(id=ObjectId(question_data['id']))

                    if answer == question.correct_answers:
                        score += question.marks

            # Update test attempt
            test_attempt.user_answers = user_answers
            test_attempt.score = score
            test_attempt.percentage = (score / test_attempt.total_marks) * 100
            test_attempt.passed = test_attempt.percentage >= test_attempt.exam.passing_score
            test_attempt.end_time = datetime.utcnow()
            test_attempt.is_completed = True

            # Calculate duration taken
            duration = (test_attempt.end_time - test_attempt.start_time).total_seconds() / 60
            test_attempt.duration_taken = int(duration)

            test_attempt.save()

            # Update user's completed tests
            user = User.objects.get(id=ObjectId(request.user['id']))
            user.completed_tests.append(test_attempt)
            user.save()

            return JsonResponse({
                'success': True,
                'score': score,
                'total_marks': test_attempt.total_marks,
                'percentage': test_attempt.percentage,
                'passed': test_attempt.passed,
                'duration_taken': test_attempt.duration_taken
            })

        except TestAttempt.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Test attempt not found'}, status=404)
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
def get_test_results(request):
    try:
        user = User.objects.get(id=ObjectId(request.user['id']))

        results = []
        for test_attempt in user.completed_tests:
            results.append({
                'id': str(test_attempt.id),
                'exam_title': test_attempt.exam.title,
                'course_title': test_attempt.course.title,
                'score': test_attempt.score,
                'total_marks': test_attempt.total_marks,
                'percentage': test_attempt.percentage,
                'passed': test_attempt.passed,
                'completed_at': test_attempt.end_time.isoformat() if test_attempt.end_time else None
            })

        return JsonResponse({'success': True, 'results': results})

    except User.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)
