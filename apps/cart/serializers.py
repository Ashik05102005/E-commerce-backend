
from rest_framework import serializers

from .models import CartItem, Cart
from apps.books.serializers import BookSerializer
from apps.books.models import Book
from django.db.models import Count , Sum , F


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

    total_items = serializers.SerializerMethodField()
    total_quantity = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = '__all__'

        extra_kwargs = {
            'id': {'read_only': True},
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
        }

    def get_total_items(self,obj):
        return obj.cart_items.count()

    def get_total_quantity(self , obj):
        res =  obj.cart_items.aggregate(
            total_quantity = Sum('quantity')
        )
        return res['total_quantity'] or 0

    def get_total_price(self , obj):
        res =  obj.cart_items.aggregate(
                    total_price = Sum(F('book__price') * F('quantity'))
        )
        return res['total_price'] or 0
        
