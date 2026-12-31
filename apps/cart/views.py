from rest_framework.generics import( ListAPIView, 
                                    GenericAPIView,
                                    CreateAPIView , )
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer

# Create your views here.

class CartListAPIView(ListAPIView):
    serializer_class = CartSerializer 
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user = self.request.user)

class CartItemCreateAPIView(CreateAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        cart , created = Cart.objects.get_or_create(
            user = self.request.user
        )
        serializer.save(cart = cart)