from rest_framework.viewsets import ModelViewSet
from .serializers import ReviewSerializer
from rest_framework.permissions import IsAuthenticated
from .models import Review
from common.permissions import IsReviewOwnerOrReadOnly


# Create your views here.
class ReviewViewSet(ModelViewSet):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated , IsReviewOwnerOrReadOnly]

    def get_queryset(self):
        return Review.objects.filter(is_active = True ).select_related('book')
    def perform_create(self, serializer):
        serializer.save()