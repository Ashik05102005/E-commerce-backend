from rest_framework import serializers
from .models import Category

class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'

        extra_kwargs = {
            'id' : {'read_only' : True},
            'created_at' : {'read_only' : True},
            'updated_at' : {'read_only' : True},
            'is_active': {'read_only': True},
        }