import razorpay

from decimal import Decimal

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.orders.models import Order, OrderStatus

from .models import Payment, PaymentStatus, PaymentMethod , PaymentAttempt
from .serializers import CreatePaymentSerializer , VerifyPaymentSerializer
from .razorpay_client import client

class CreatePaymentAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        #  Validate request data
        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data['order_id']

        # Find the user's order
        with transaction.atomic():
            # Find and lock user's order
            order = Order.objects.select_for_update().filter(
                id=order_id,
                user=request.user
            ).first()

            if not order:
                return Response(
                    {'message': 'Order not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Check order status
            if order.status != OrderStatus.PENDING:
                return Response(
                    {'message': 'This order is not eligible for payment.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get or create payment record
            payment, created = Payment.objects.get_or_create(
                order=order,
                defaults={
                    'amount': order.total_amount,
                    'payment_method': PaymentMethod.RAZORPAY,
                    'status': PaymentStatus.PENDING
                }
            )

            # Prevent paying an already successful payment
            if payment.status == PaymentStatus.SUCCESS:
                return Response(
                    {'message': 'Payment has already been completed.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Check payment amount
            if payment.amount != order.total_amount:
                return Response(
                    {'message': 'Payment amount does not match order amount.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            latest_attempt = payment.attempts.order_by('-created_at').first()

            if latest_attempt and latest_attempt.status == PaymentStatus.PENDING :
                return Response({
                    'message' : 'Payment attempt already exists.',
                    'payment_id' : str(payment.id) ,
                    'attempt_id' : str(latest_attempt.id),
                    'order_number' : order.order_number ,
                    'razorpay_order_id': latest_attempt.razorpay_order_id,
                    'key_id' : settings.RAZORPAY_KEY_ID,
                    'amount' : int(latest_attempt.amount * Decimal('100')),
                    'currency' : 'INR'
                }, status=status.HTTP_200_OK)

            # Convert rupees into paise
            amount_in_paise = int(
                payment.amount * Decimal('100')
            )

            # Create Razorpay order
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

            attempt = PaymentAttempt.objects.create(
                payment = payment ,
                razorpay_order_id = razorpay_order['id'],
                amount = payment.amount , 
                status = PaymentStatus.PENDING
            )
            

        # Return payment information
        return Response(
            {
                'message': 'Razorpay payment attempt created successfully.',
                'payment_id': str(payment.id),
                'attempt_id': str(attempt.id),
                'order_number': order.order_number,
                'razorpay_order_id': attempt.razorpay_order_id,
                'key_id': settings.RAZORPAY_KEY_ID,
                'amount': amount_in_paise,
                'currency': 'INR'
            },
            status=status.HTTP_201_CREATED
        )


class VerifyPaymentAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        # Validate request data
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        razorpay_order_id = serializer.validated_data['razorpay_order_id']
        razorpay_payment_id = serializer.validated_data['razorpay_payment_id']
        razorpay_signature = serializer.validated_data['razorpay_signature']

        # Find payment attempt belonging to current user
        attempt = PaymentAttempt.objects.filter(
            razorpay_order_id=razorpay_order_id,
            payment__order__user=request.user
        ).select_related('payment', 'payment__order').first()

        if not attempt:
            return Response(
                {'message': 'Payment attempt not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # 3. Verify Razorpay signature
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })

        except razorpay.errors.SignatureVerificationError:
            return Response(
                {'message': 'Invalid payment signature.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # Fetch payment details directly from Razorpay
        try:
            razorpay_payment = client.payment.fetch(
                razorpay_payment_id
            )

        except Exception:
            return Response(
                {'message': 'Unable to verify payment with Razorpay.'},
                status=status.HTTP_502_BAD_GATEWAY
            )

        # Expected amount in paise
        expected_amount = int(
            attempt.amount * Decimal('100')
        )

        # Verify Razorpay order ID
        if razorpay_payment['order_id'] != razorpay_order_id:
            return Response(
                {'message': 'Razorpay order ID mismatch.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify amount
        if razorpay_payment['amount'] != expected_amount:
            return Response(
                {'message': 'Payment amount mismatch.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify currency
        if razorpay_payment['currency'] != 'INR':
            return Response(
                {'message': 'Payment currency mismatch.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify captured status
        if razorpay_payment['status'] != 'captured':
            return Response(
                {'message': 'Payment has not been captured.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 4. Update payment attempt, payment and order
        with transaction.atomic():

            # Lock the parent payment first
            payment = Payment.objects.select_for_update().get(
                id=attempt.payment_id
            )

            # Lock the individual attempt
            attempt = PaymentAttempt.objects.select_for_update().get(
                id=attempt.id
            )

            order = Order.objects.select_for_update().get(
                id=payment.order_id
            )

            # 5. Prevent duplicate successful payment
            if payment.status == PaymentStatus.SUCCESS:
                return Response(
                    {'message': 'Payment already verified.'},
                    status=status.HTTP_200_OK
                )

            # 6. Check order status
            if order.status != OrderStatus.PENDING:
                return Response(
                    {'message': 'This order is no longer eligible for payment.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 7. Check attempt status
            if attempt.status != PaymentStatus.PENDING:
                return Response(
                    {'message': 'This payment attempt is no longer pending.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 8. Update individual attempt
            attempt.transaction_id = razorpay_payment_id
            attempt.status = PaymentStatus.SUCCESS

            attempt.save(
                update_fields=[
                    'transaction_id',
                    'status',
                    'updated_at'
                ]
            )

            # 9. Update overall payment
            payment.status = PaymentStatus.SUCCESS

            payment.save(
                update_fields=[
                    'status',
                    'updated_at'
                ]
            )

            # 10. Confirm order
            order.status = OrderStatus.CONFIRMED

            order.save(
                update_fields=['status', 'updated_at']
            )

        return Response(
            {
                'message': 'Payment verified successfully.',
                'payment_id': str(payment.id),
                'attempt_id': str(attempt.id),
                'transaction_id': attempt.transaction_id,
                'payment_status': payment.status,
                'attempt_status': attempt.status,
                'order_status': order.status
            },
            status=status.HTTP_200_OK
        )



class FailedPaymentApiView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        # 1. Validate request data
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        razorpay_order_id = serializer.validated_data['razorpay_order_id']

        # 2. Find payment attempt belonging to current user
        attempt = PaymentAttempt.objects.filter(
            razorpay_order_id=razorpay_order_id,
            payment__order__user=request.user
        ).select_related('payment', 'payment__order').first()

        if not attempt:
            return Response(
                {'message': 'Payment attempt not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # 3. Update attempt inside transaction
        with transaction.atomic():

            # Lock parent payment
            payment = Payment.objects.select_for_update().get(
                id=attempt.payment_id
            )

            # Lock individual attempt
            attempt = PaymentAttempt.objects.select_for_update().get(
                id=attempt.id
            )

            order = Order.objects.select_for_update().get(
                id=payment.order_id
            )

            # 4. Prevent changing successful payment
            if payment.status == PaymentStatus.SUCCESS:
                return Response(
                    {'message': 'This payment is already successful.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 5. Check order status
            if order.status != OrderStatus.PENDING:
                return Response(
                    {'message': 'This order is no longer eligible for payment.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 6. Check attempt status
            if attempt.status == PaymentStatus.SUCCESS:
                return Response(
                    {'message': 'This payment attempt is already successful.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if attempt.status == PaymentStatus.FAILED:
                return Response(
                    {'message': 'This payment attempt is already marked as failed.'},
                    status=status.HTTP_200_OK
                )

            # 7. Update only the individual attempt
            attempt.status = PaymentStatus.FAILED

            attempt.save(
                update_fields=['status', 'updated_at']
            )

        # 8. Return response
        return Response(
            {
                'message': 'Payment attempt marked as failed.',
                'payment_id': str(payment.id),
                'attempt_id': str(attempt.id),
                'order_number': order.order_number,
                'attempt_status': attempt.status,
                'payment_status': payment.status,
                'order_status': order.status
            },
            status=status.HTTP_200_OK
        )
