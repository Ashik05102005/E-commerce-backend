
from rest_framework import serializers

from .models import CartItem, Cart
from apps.books.serializers import BookSerializer
from apps.books.models import Book


class CartItemSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)

    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.filter(is_active=True),
        source='book',
        write_only=True
    )

    class Meta:
        model = CartItem
        fields = '__all__'

        extra_kwargs = {
            'id': {'read_only': True},
            'cart': {'read_only': True},
            'added_at': {'read_only': True},
        }


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(
        source='cart_items',
        read_only=True,
        many=True
    )

    user = serializers.HiddenField(
        default=serializers.CurrentUserDefault()
    )

    class Meta:
        model = Cart
        fields = '__all__'

        extra_kwargs = {
            'id': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }
