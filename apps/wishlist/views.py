from rest_framework.viewsets import ModelViewSet
from .models import Wishlist, WishlistItem
from .serializers import WishlistItemSerializer
from rest_framework.permissions import IsAuthenticated

# Create your views here.

class WishlistItemViewSetAPI(ModelViewSet):
    serializer_class = WishlistItemSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        
        return WishlistItem.objects.filter(
            wishlist__user = self.request.user
        )

    def perform_create(self, serializer):
        wishlist , created = Wishlist.objects.get_or_create(
            user = self.request.user
        )

        book = serializer.validated_data['book']

        item , created = WishlistItem.objects.get_or_create(
            wishlist = wishlist ,
            book = book
        )

        serializer.instance = item