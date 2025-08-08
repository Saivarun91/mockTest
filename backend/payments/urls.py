from django.urls import path
from payments.views import (
    create_payment_order,
    verify_payment,
    razorpay_webhook,
    get_user_enrollments
)

urlpatterns = [
    path('create-order/', create_payment_order, name='create-payment-order'),
    path('verify/', verify_payment, name='verify-payment'),
    path('webhook/', razorpay_webhook, name='razorpay-webhook'),
    path('enrollments/', get_user_enrollments, name='get-user-enrollments'),
]
