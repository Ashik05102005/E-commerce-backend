from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .serializers import ReviewSerializer
from .models import Review
from common.permissions import IsReviewOwnerOrReadOnly
from apps.books.views import get_book_queryset


class ReviewViewSet(ModelViewSet):
    serializer_class = ReviewSerializer

    permission_classes = [
        IsAuthenticated,
        IsReviewOwnerOrReadOnly
    ]

    filterset_fields = ['book', 'rating']
    search_fields = ['title', 'comment']
    ordering_fields = ['created_at', 'rating']
    ordering = ['-rating']

    def get_queryset(self):
        return Review.objects.filter(
            is_active=True
        ).select_related(
            'book'
        ).prefetch_related(
            'book__category'
        )

    def get_serializer(self, *args, **kwargs):
        return super().get_serializer(*args, **kwargs)