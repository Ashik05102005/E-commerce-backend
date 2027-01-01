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
from django.db.models import Avg, Count, Q

def get_book_queryset():
    return Book.objects.filter(
        is_active=True
    ).select_related(
        'category'
    ).annotate(
        average_rating=Avg(
            'reviews__rating',
            filter=Q(reviews__is_active=True)
        ),
        total_reviews=Count(
            'reviews',
            filter=Q(reviews__is_active=True)
        ),
        rating_5=Count(
            'reviews',
            filter=Q(reviews__is_active=True, reviews__rating=5)
        ),
        rating_4=Count(
            'reviews',
            filter=Q(reviews__is_active=True, reviews__rating=4)
        ),
        rating_3=Count(
            'reviews',
            filter=Q(reviews__is_active=True, reviews__rating=3)
        ),
        rating_2=Count(
            'reviews',
            filter=Q(reviews__is_active=True, reviews__rating=2)
        ),
        rating_1=Count(
            'reviews',
            filter=Q(reviews__is_active=True, reviews__rating=1)
        )
    )


class BookListAPIView(ListAPIView):
    queryset = get_book_queryset()
    serializer_class = BookSerializer
    permission_classes = [AllowAny]

class BookDetailAPIView(RetrieveAPIView):
    queryset = get_book_queryset()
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
        instance.save(update_fields = ['is_active'])
