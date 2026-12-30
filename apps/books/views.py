from rest_framework.generics import (
    ListAPIView,
    RetrieveAPIView,
    CreateAPIView,
    UpdateAPIView,
    DestroyAPIView
)

from rest_framework.permissions import AllowAny

from .models import Book
from .serializers import BookSerializer
from common.permissions import IsAdminGroup


class BookListAPIView(ListAPIView):
    queryset = Book.objects.filter(is_active = True).select_related('category')
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

class BookDetailAPIView(RetrieveAPIView):
    queryset = Book.objects.filter(is_active = True).select_related('category')
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

class BookCreateAPIView(CreateAPIView):
    serializer_class = BookSerializer
    permission_classes = [IsAdminGroup]

class BookUpdateAPIView(UpdateAPIView):
    serializer_class = BookSerializer
    queryset = Book.objects.filter(is_active = True).select_related('category')
    permission_classes = [IsAdminGroup]

class BookDeleteAPIView(DestroyAPIView):
    queryset = Book.objects.filter(is_active = True)
    permission_classes = [IsAdminGroup]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(updade_fields = ['is_active'])
