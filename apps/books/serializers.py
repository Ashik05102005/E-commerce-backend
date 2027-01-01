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
    class Meta :
        model = Book
        fields = '__all__'

        extra_kwargs = {
                    'id' : {'read_only' : True},
                    'created_at' : {'read_only' : True},
                    'updated_at' : {'read_only' : True},
                    'is_active': {'read_only': True},
                }

    
    def get_average_rating(self, obj):
        res = obj.reviews.filter(is_active = True).aggregate(average = Avg('rating'))
        return res['average'] or 0

    def get_total_reviews(self, obj):
        return obj.reviews.filter(is_active = True).count()



    def get_rating_distribution(self, obj):
        reviews = obj.reviews.filter(is_active=True)

        distribution = reviews.values('rating').annotate(
            total=Count('id')
        )

        result = {str(i): 0 for i in range(1, 6)}

        for item in distribution:
            result[str(item['rating'])] = item['total']

        return result