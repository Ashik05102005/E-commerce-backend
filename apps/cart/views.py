from rest_framework.generics import( ListAPIView, 
                                    GenericAPIView,
                                    CreateAPIView ,
                                    UpdateAPIView ,
                                    DestroyAPIView ,)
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
        book = serializer.validated_data['book']
        quantity = serializer.validated_data.get('quantity' , 1)

        cart_item,created = CartItem.objects.get_or_create(
            cart = cart , 
            book = book ,
            defaults={'quantity' : quantity}
        )
        if not created :
            cart_item.quantity += quantity
            cart_item.save(update_fields=['quantity'])
        serializer.instance = cart_item


        
class CartItemUpdateAPIView(UpdateAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user = self.request.user)
    
class CartItemDeleteAPIView(DestroyAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user = self.request.user)