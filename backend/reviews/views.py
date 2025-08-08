import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from common.middleware import authenticate
from courses.models import Course
from .models import Review
from bson import ObjectId


@csrf_exempt
@authenticate
def post_review(request, id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Only POST method allowed'}, status=405)

    try:
        data = json.loads(request.body)
        rating = float(data.get('rating'))
        comment = data.get('comment')
        # userId = request.user.id
        # userId = request.user['id']

        course = Course.objects.get(id=id)

        # Prevent multiple reviews by same user (optional)

        user_id = request.user['id']

        # Prevent multiple reviews by same user
        existing_review = Review.objects(course=course, userId=user_id).first()
        if existing_review:
            return JsonResponse({'success': False, 'message': 'You already reviewed this course'}, status=400)

        # Create review
        new_review = Review(
            course=course,
            userId=user_id,
            rating=rating,
            comment=comment
        )
        new_review.save()

        # Recalculate rating
        all_reviews = Review.objects(course=course)
        total_rating = sum([r.rating for r in all_reviews])
        rating_count = all_reviews.count()
        avg_rating = round(total_rating / rating_count,
                           2) if rating_count > 0 else 0.0

        # Update course rating info
        course.update(
            totalRating=total_rating,
            ratingCount=rating_count,
            avgRating=avg_rating
        )

        return JsonResponse({'success': True, 'message': 'Review added and rating updated'})
    except Course.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Course not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@csrf_exempt
def get_reviews_for_course(request, id):
    if request.method == 'GET':
        try:
            course = Course.objects.get(_id=id)
            reviews = Review.objects(course=course)
            review_list = []
            for r in reviews:
                review_list.append({
                    'userId': r.userId,
                    'rating': r.rating,
                    'comment': r.comment,
                    'createdAt': r.createdAt.strftime('%Y-%m-%d %H:%M')
                })
            return JsonResponse({'success': True, 'reviews': review_list})
        except Course.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Course not found'}, status=404)
