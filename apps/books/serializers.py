from rest_framework import serializers
from apps.categories.serializers import CategorySerializer
from .models import Book
from apps.categories.models import Category
from django.db.models import Avg , Count ,Q

class BookSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only = True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset = Category.objects.filter(is_active = True),
        source = 'category' , 
        write_only = True
    )
    average_rating = serializers.FloatField(
        read_only=True,
        allow_null=True
    )

    total_reviews = serializers.IntegerField(read_only=True)
    rating_distribution = serializers.SerializerMethodField()
    class Meta :
        model = Book
        fields = '__all__'

        extra_kwargs = {
                    'id' : {'read_only' : True},
                    'created_at' : {'read_only' : True},
                    'updated_at' : {'read_only' : True},
                    'is_active': {'read_only': True},
                }

    



    def get_rating_distribution(self, obj):
        return {
            "5": obj.rating_5,
            "4": obj.rating_4,
            "3": obj.rating_3,
            "2": obj.rating_2,
            "1": obj.rating_1,
        }