from rest_framework import serializers
from apps.books.serializers import BookSerializer
from apps.books.models import Book
from .models import Review
from django.db.models import Avg , Count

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
    def validate(self, attrs):
        user = self.context['request'].user
        book = attrs.get('book')

        if self.instance :
            book = attrs.get('book' , self.instance.book)

        existing_review = Review.objects.filter(
            user = user ,
            book = book
        )

        if self.instance:
            existing_review = existing_review.exclude(id = self.instance.id)

        if existing_review.exists():
            raise serializers.ValidationError(
            "You have already reviewed this book."
            )
        
        return attrs