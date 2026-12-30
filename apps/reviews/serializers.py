from rest_framework import serializers
from apps.books.serializers import BookSerializer
from apps.books.models import Book
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):

    book = BookSerializer(read_only = True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset = Book.objects.filter(is_active = True) ,
        source = 'book' , 
        write_only = True
    )
    user = serializers.HiddenField(
        default = serializers.CurrentUserDefault()
    )
    class Meta :
        model = Review
        fields = '__all__'
        extra_kwargs = {
            'id' : {'read_only' : True},
            'created_at' : {'read_only' : True},
            'updated_at' : {'read_only' : True},
            'is_verified' : {'read_only' : True},
            'is_active': {'read_only': True},
        }