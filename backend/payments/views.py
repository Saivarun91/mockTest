import json
import razorpay
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from common.middleware import authenticate
from .models import Payment, Enrollment
from courses.models import Course
from users.models import User
from bson import ObjectId
from datetime import datetime, timedelta
import hashlib
import hmac


# Initialize Razorpay client
client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


@csrf_exempt
@authenticate
def create_payment_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            course_id = data.get('course_id')
            
            if not course_id:
                return JsonResponse({'success': False, 'message': 'Course ID is required'}, status=400)
            
            course = Course.objects.get(id=ObjectId(course_id))
            user = User.objects.get(id=ObjectId(request.user['id']))
            
            # Check if already enrolled
            if course in user.enrolled_courses:
                return JsonResponse({'success': False, 'message': 'Already enrolled in this course'}, status=400)
            
            # Create Razorpay order
            order_data = {
                'amount': int(course.price * 100),  # Convert to paise
                'currency': 'INR',
                'receipt': f'course_{course_id}_{user.id}',
                'notes': {
                    'course_id': str(course.id),
                    'user_id': str(user.id)
                }
            }
            
            order = client.order.create(data=order_data)
            
            # Create payment record
            payment = Payment(
                user=user,
                course=course,
                razorpay_order_id=order['id'],
                amount=course.price,
                currency='INR'
            )
            payment.save()
            
            return JsonResponse({
                'success': True,
                'order_id': order['id'],
                'amount': order['amount'],
                'currency': order['currency'],
                'payment_id': str(payment.id)
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
def verify_payment(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            payment_id = data.get('payment_id')
            razorpay_payment_id = data.get('razorpay_payment_id')
            razorpay_signature = data.get('razorpay_signature')
            
            if not all([payment_id, razorpay_payment_id, razorpay_signature]):
                return JsonResponse({'success': False, 'message': 'Missing payment details'}, status=400)
            
            # Verify signature
            text = f"{data.get('razorpay_order_id')}|{razorpay_payment_id}"
            signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode(),
                text.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if signature != razorpay_signature:
                return JsonResponse({'success': False, 'message': 'Invalid signature'}, status=400)
            
            # Update payment record
            payment = Payment.objects.get(id=ObjectId(payment_id))
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.status = 'completed'
            payment.save()
            
            # Create enrollment
            enrollment = Enrollment(
                user=payment.user,
                course=payment.course,
                payment=payment,
                expires_at=datetime.utcnow() + timedelta(days=365)  # 1 year access
            )
            enrollment.save()
            
            # Update user's enrolled courses
            user = payment.user
            user.enrolled_courses.append(payment.course)
            user.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Payment verified and enrollment successful',
                'enrollment_id': str(enrollment.id)
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
def razorpay_webhook(request):
    if request.method == 'POST':
        try:
            # Verify webhook signature
            webhook_signature = request.headers.get('X-Razorpay-Signature')
            webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET
            
            # Verify signature
            expected_signature = hmac.new(
                webhook_secret.encode(),
                request.body,
                hashlib.sha256
            ).hexdigest()
            
            if webhook_signature != expected_signature:
                return JsonResponse({'success': False, 'message': 'Invalid webhook signature'}, status=400)
            
            # Process webhook
            webhook_data = json.loads(request.body)
            event = webhook_data.get('event')
            
            if event == 'payment.captured':
                payment_id = webhook_data['payload']['payment']['entity']['id']
                order_id = webhook_data['payload']['payment']['entity']['order_id']
                
                # Update payment status
                payment = Payment.objects.get(razorpay_order_id=order_id)
                payment.razorpay_payment_id = payment_id
                payment.status = 'completed'
                payment.save()
                
                # Create enrollment if not exists
                if not Enrollment.objects.filter(payment=payment).first():
                    enrollment = Enrollment(
                        user=payment.user,
                        course=payment.course,
                        payment=payment,
                        expires_at=datetime.utcnow() + timedelta(days=365)
                    )
                    enrollment.save()
                    
                    # Update user's enrolled courses
                    user = payment.user
                    user.enrolled_courses.append(payment.course)
                    user.save()
            
            return JsonResponse({'success': True, 'message': 'Webhook processed'})
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)


@csrf_exempt
@authenticate
def get_user_enrollments(request):
    try:
        user = User.objects.get(id=ObjectId(request.user['id']))
        
        enrollments = []
        for course in user.enrolled_courses:
            enrollment = Enrollment.objects.get(user=user, course=course)
            enrollments.append({
                'course_id': str(course.id),
                'course_title': course.title,
                'enrolled_at': enrollment.enrolled_at.isoformat(),
                'expires_at': enrollment.expires_at.isoformat() if enrollment.expires_at else None,
                'progress_percentage': enrollment.progress_percentage,
                'is_active': enrollment.is_active
            })
        
        return JsonResponse({'success': True, 'enrollments': enrollments})
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)
