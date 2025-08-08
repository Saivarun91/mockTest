import json
from django.http import JsonResponse
from bson import ObjectId
from django.views.decorators.csrf import csrf_exempt
from common.middleware import authenticate, restrict
from .models import Result


@authenticate
@restrict(['user'])
def get_student_results(request):
    try:
        user_id = request.user.get('id')
        results = Result.objects(student=ObjectId(
            user_id)).order_by('-attempted_at')

        history = []
        for r in results:
            history.append({
                "id": str(r.id),
                "exam": {
                    "id": str(r.exam.id),
                    "title": r.exam.title
                },
                "score": r.score,
                "correct_answers": r.correct_answers,
                "wrong_answers": r.wrong_answers,
                "total_questions": r.total_questions,
                "attempted_at": r.attempted_at.isoformat()
            })

        return JsonResponse({"success": True, "results": history})
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=400)


@authenticate
@restrict(['user'])
def review_exam(request, result_id):
    try:
        if not ObjectId.is_valid(result_id):
            return JsonResponse({"success": False, "message": "Invalid result ID"}, status=400)

        result = Result.objects.get(id=ObjectId(result_id))
        exam = result.exam

        review_data = []
        for ans in result.answers:
            q_index = ans["question_index"]
            question = exam.questions[q_index]

            review_data.append({
                "question_text": question.get("question_text"),
                "options": question.get("options"),
                "selected": ans["selected"],
                "correct_answers": question.get("correct_answers"),
                "is_correct": ans["is_correct"],
                "explanation": question.get("explanation")
            })

        return JsonResponse({
            "success": True,
            "exam": {
                "title": exam.title,
                "score": result.score,
                "correct": result.correct_answers,
                "wrong": result.wrong_answers,
                "total": result.total_questions
            },
            "review": review_data
        })
    except Result.DoesNotExist:
        return JsonResponse({"success": False, "message": "Result not found"}, status=404)
    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=400)
