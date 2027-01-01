from decimal import Decimal

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.orders.models import Order, OrderStatus

from .models import Payment, PaymentStatus, PaymentMethod
from .serializers import CreatePaymentSerializer
from .razorpay_client import client

class CreatePaymentAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        # 1. Validate request data
        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data['order_id']

        # 2. Find the user's order
        with transaction.atomic():

            order = Order.objects.select_for_update().filter(
                id=order_id,
                user=request.user
            ).first()

            if not order:
                return Response(
                    {'message': 'Order not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # 3. Check order status
            if order.status != OrderStatus.PENDING:
                return Response(
                    {'message': 'This order is not eligible for payment.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 4. Get or create payment record
            payment, created = Payment.objects.get_or_create(
                order=order,
                defaults={
                    'amount': order.total_amount,
                    'payment_method': PaymentMethod.RAZORPAY,
                    'status': PaymentStatus.PENDING
                }
            )

            # 5. Prevent paying an already successful payment
            if payment.status == PaymentStatus.SUCCESS:
                return Response(
                    {'message': 'Payment has already been completed.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 6. Check payment amount
            if payment.amount != order.total_amount:
                return Response(
                    {'message': 'Payment amount does not match order amount.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 7. Reuse existing Razorpay order for retries
            if payment.razorpay_order_id:
                return Response(
                    {
                        'message': 'Payment order already exists.',
                        'razorpay_order_id': payment.razorpay_order_id,
                        'key_id': settings.RAZORPAY_KEY_ID,
                        'amount': int(payment.amount * Decimal('100')),
                        'currency': 'INR',
                        'payment_id': str(payment.id),
                        'order_number': order.order_number
                    },
                    status=status.HTTP_200_OK
                )

            # 8. Convert rupees into paise
            amount_in_paise = int(
                payment.amount * Decimal('100')
            )

            # 9. Create Razorpay order
            razorpay_data = {
                'amount': amount_in_paise,
                'currency': 'INR',
                'receipt': order.order_number
            }

            try:

                razorpay_order = client.order.create(
                    data=razorpay_data
                )

            except Exception:
                return Response(
                    {
                        'message': 'Unable to create Razorpay order. Please try again.'
                    },
                    status=status.HTTP_502_BAD_GATEWAY
                )

            # 10. Save Razorpay order ID
            payment.razorpay_order_id = razorpay_order['id']

            payment.save(
                update_fields=[
                    'razorpay_order_id',
                    'updated_at'
                ]
            )

        # 11. Return payment information
        return Response(
            {
                'message': '.',
                'payment_id': str(payment.id),
                'order_number': order.order_number,
                'razorpay_order_id': razorpay_order['id'],
                'key_id': settings.RAZORPAY_KEY_ID,
                'amount': amount_in_paise,
                'currency': 'INR'
            },
            status=status.HTTP_201_CREATED
        )