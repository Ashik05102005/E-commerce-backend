from rest_framework import serializers
from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = '__all__'

        extra_kwargs = {
            'id': {'read_only': True},
            'order': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
            'transaction_id': {'read_only': True},
            'amount': {'read_only': True},
            'status': {'read_only': True},
        }

class CreatePaymentSerializer(serializers.Serializer):
    order_id = serializers.UUIDField()

class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature = serializers.CharField()