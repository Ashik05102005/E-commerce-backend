from rest_framework import serializers
from .models import Wishlist , WishlistItem
from apps.books.serializers import BookSerializer
from apps.books.models import Book

class WishlistItemSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only = True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset = Book.objects.filter(is_active = True),
        source = 'book' , 
        write_only=True
    )
    class Meta : 
        model = WishlistItem
        fields = '__all__'
        extra_kwargs = {
            'id' : {'read_only' : True} , 
            'wishlist': {'read_only': True},
            'added_at' : {'read_only' : True}
        }
class WishlistSerializer(serializers.ModelSerializer) :
    items = WishlistItemSerializer(many = True , read_only = True ,  source='wishlist_items',)
    user = serializers.HiddenField(
        default = serializers.CurrentUserDefault()
    )
    class Meta :
        model = Wishlist 
        fields = '__all__'

        extra_kwargs = {
            'id' : {'read_only' : True},
            'added_at' : {'read_only' : True},
            'updated_at' : {'read_only' : True},
        }