from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from common.middleware import authenticate
# from .models import ChatRoom, Message
from users.models import User
from courses.models import Course
from bson import ObjectId
import json


# Temporarily disabled chat system views
# @csrf_exempt
# @authenticate
# def create_chat_room(request):
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             course_id = data.get('course_id')
#             mentor_id = data.get('mentor_id')
#             
#             user = User.objects.get(id=ObjectId(request.user['id']))
#             course = Course.objects.get(id=ObjectId(course_id))
#             mentor = User.objects.get(id=ObjectId(mentor_id))
#             
#             # Check if user is enrolled in the course
#             if course not in user.enrolled_courses:
#                 return JsonResponse({'success': False, 'message': 'You must be enrolled in this course'}, status=403)
#             
#             # Check if mentor is assigned to this course
#             if course not in mentor.assigned_courses:
#                 return JsonResponse({'success': False, 'message': 'Mentor not assigned to this course'}, status=403)
#             
#             # Create or get existing chat room
#             chat_room, created = ChatRoom.objects.get_or_create(
#                 course=course,
#                 student=user,
#                 mentor=mentor,
#                 defaults={'is_active': 'active'}
#             )
#             
#             return JsonResponse({
#                 'success': True,
#                 'chat_room_id': str(chat_room.id),
#                 'created': created
#             })
#             
#         except Exception as e:
#             return JsonResponse({'success': False, 'message': str(e)}, status=400)


# @csrf_exempt
# @authenticate
# def send_message(request):
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             chat_room_id = data.get('chat_room_id')
#             message_text = data.get('message_text')
#             message_type = data.get('message_type', 'text')
#             
#             if not message_text:
#                 return JsonResponse({'success': False, 'message': 'Message text is required'}, status=400)
#             
#             user = User.objects.get(id=ObjectId(request.user['id']))
#             chat_room = ChatRoom.objects.get(id=ObjectId(chat_room_id))
#             
#             # Determine receiver
#             receiver = chat_room.mentor if user == chat_room.student else chat_room.student
#             
#             message = Message(
#                 chat_room=chat_room,
#                 sender=user,
#                 receiver=receiver,
#                 message_text=message_text,
#                 message_type=message_type
#             )
#             message.save()
#             
#             return JsonResponse({
#                 'success': True,
#                 'message_id': str(message.id),
#                 'message': {
#                     'id': str(message.id),
#                     'text': message.message_text,
#                     'type': message.message_type,
#                     'sender_id': str(message.sender.id),
#                     'sender_name': message.sender.name,
#                     'timestamp': message.created_at.isoformat()
#                 }
#             })
#             
#         except Exception as e:
#             return JsonResponse({'success': False, 'message': str(e)}, status=400)


# @csrf_exempt
# @authenticate
# def get_messages(request, chat_room_id):
#     try:
#         user = User.objects.get(id=ObjectId(request.user['id']))
#         chat_room = ChatRoom.objects.get(id=ObjectId(chat_room_id))
#         
#         # Check if user is part of this chat room
#         if user not in [chat_room.student, chat_room.mentor]:
#             return JsonResponse({'success': False, 'message': 'Unauthorized'}, status=403)
#         
#         messages = Message.objects.filter(chat_room=chat_room).order_by('created_at')
#         
#         message_list = []
#         for message in messages:
#             message_list.append({
#                 'id': str(message.id),
#                 'text': message.message_text,
#                 'type': message.message_type,
#                 'sender_id': str(message.sender.id),
#                 'sender_name': message.sender.name,
#                 'is_sender': message.sender == user,
#                 'timestamp': message.created_at.isoformat(),
#                 'is_read': message.is_read
#             })
#             
#             # Mark messages as read if receiver is current user
#             if message.receiver == user and message.is_read == 'unread':
#                 message.is_read = 'read'
#                 message.save()
#         
#         return JsonResponse({
#             'success': True,
#             'messages': message_list,
#             'chat_room': {
#                 'id': str(chat_room.id),
#                 'course_title': chat_room.course.title,
#                 'student_name': chat_room.student.name,
#                 'mentor_name': chat_room.mentor.name
#             }
#         })
#         
#     except Exception as e:
#         return JsonResponse({'success': False, 'message': str(e)}, status=400)


# @csrf_exempt
# @authenticate
# def get_user_chats(request):
#     try:
#         user = User.objects.get(id=ObjectId(request.user['id']))
#         
#         # Get all chat rooms where user is student or mentor
#         chat_rooms = ChatRoom.objects.filter(
#             is_active='active'
#         ).filter(
#             student=user
#         ) | ChatRoom.objects.filter(
#             is_active='active'
#         ).filter(
#             mentor=user
#         )
#         
#         chat_list = []
#         for chat_room in chat_rooms:
#             # Get last message
#             last_message = Message.objects.filter(chat_room=chat_room).order_by('-created_at').first()
#             
#             # Get unread count
#             unread_count = Message.objects.filter(
#                 chat_room=chat_room,
#                 receiver=user,
#                 is_read='unread'
#             ).count()
#             
#             chat_list.append({
#                 'chat_room_id': str(chat_room.id),
#                 'course_title': chat_room.course.title,
#                 'other_user_name': chat_room.mentor.name if user == chat_room.student else chat_room.student.name,
#                 'last_message': last_message.message_text if last_message else '',
#                 'last_message_time': last_message.created_at.isoformat() if last_message else '',
#                 'unread_count': unread_count
#             })
#         
#         return JsonResponse({'success': True, 'chats': chat_list})
#         
#     except Exception as e:
#         return JsonResponse({'success': False, 'message': str(e)}, status=400)
