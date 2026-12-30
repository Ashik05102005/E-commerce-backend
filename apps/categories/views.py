
from rest_framework.generics import (
    ListAPIView,
    RetrieveAPIView,
    CreateAPIView,
    UpdateAPIView,
    DestroyAPIView
)

from rest_framework.permissions import AllowAny

from .models import Category
from .serializers import CategorySerializer
from common.permissions import IsAdminGroup


class CategoryListAPIView(ListAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class CategoryDetailAPIView(RetrieveAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class CategoryCreateAPIView(CreateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [IsAdminGroup]


class CategoryUpdateAPIView(UpdateAPIView):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [IsAdminGroup]


class CategoryDeleteAPIView(DestroyAPIView):
    queryset = Category.objects.filter(is_active=True)
    permission_classes = [IsAdminGroup]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active'])
