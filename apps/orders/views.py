import uuid

from django.db import transaction
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated , IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView , RetrieveAPIView
from rest_framework.filters import SearchFilter 

from .serializers import CreateOrderSerializer , OrderItemSerializer , OrderSerializer , OrderStatusUpdateSerializer
from apps.cart.models import Cart, CartItem
from .models import Order, OrderItem, OrderStatus
from apps.books.models import Book

class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=CreateOrderSerializer,
        responses={201: OrderSerializer}
    )
    def post(self , request):
        serializer = CreateOrderSerializer(
            data = request.data ,
            context = {'request' : request}
        )
        serializer.is_valid(raise_exception=True)

        address = serializer.validated_data['address']

        cart = Cart.objects.filter(
            user = request.user
        ).first()

        if not cart :
            return Response(
                {'message' : 'Your cart is empty.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cart_items = cart.cart_items.select_related('book')

        if not cart_items.exists():
            return Response(
                {'message' : 'Your cart is empty.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        subtotal = Decimal('0.00')

        for item in cart_items:
            if item.quantity > item.book.stock :
                return Response(
                    {
                        'message': f'Insufficient stock for {item.book.title}'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            subtotal += item.book.price * item.quantity

        order_number = f"INK-{uuid.uuid4().hex[:10].upper()}"

        with transaction.atomic():
            order = Order.objects.create(
                    user=request.user,
                    address=address,
                    order_number=order_number,
                    status=OrderStatus.PENDING,

                    full_name=address.full_name,
                    phone=address.phone,
                    address_line=address.address_line,
                    city=address.city,
                    state=address.state,
                    postal_code=address.postal_code,
                    country=address.country,

                    subtotal=subtotal,
                    shipping_fee=Decimal('50.00'),
                    discount=Decimal('0.00'),
                    total_amount=subtotal + Decimal('50.00')
                )

            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    book=item.book,
                    book_title=item.book.title,
                    price_at_purchase=item.book.price,
                    quantity=item.quantity
                )

                item.book.stock -= item.quantity
                item.book.save(update_fields = ['stock'])
            
            cart.cart_items.all().delete()

        response_serializer = OrderSerializer(
            order , context = {'request' : request}
        )

        return Response(
            response_serializer.data ,
            status=status.HTTP_201_CREATED
        )
        

class OrderListAPIView(ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = []

    def get_queryset(self):
        return Order.objects.filter(user = self.request.user)

class OrderDetailAPIView(RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    filterset_fields = ['status']
    search_fields = ['order_number']
    ordering_fields = ['created_at' , 'total_amount']

    def get_queryset(self):
        return Order.objects.filter(
            user = self.request.user
        )

class OrderCancelAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        with transaction.atomic():
            try:
                order = Order.objects.select_for_update().get(
                    id=pk,
                    user=request.user
                )
            except Order.DoesNotExist:
                return Response(
                    {"message": "Order does not exist."},
                    status=status.HTTP_404_NOT_FOUND
                )

            if order.status not in [
                OrderStatus.PENDING,
                OrderStatus.CONFIRMED
            ]:
                return Response(
                    {"message": "Cancellation is not possible."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            for item in order.order_items.select_related('book'):
                book = Book.objects.select_for_update().get(
                    id=item.book_id
                )
                book.stock += item.quantity
                book.save(update_fields=['stock'])

            order.status = OrderStatus.CANCELLED
            order.save(update_fields=['status'])

        serializer = OrderSerializer(
            order,
            context={'request': request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
    
class OrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAdminUser]

    @extend_schema(
        request=OrderStatusUpdateSerializer,
        responses={200: OrderStatusUpdateSerializer}
    )
    def patch(self , request,pk):
        try:
            order = Order.objects.get(id=pk)
        except Order.DoesNotExist:
            return Response(
                {"message": "Order does not exist"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = OrderStatusUpdateSerializer(order ,data = request.data , partial = True )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data , status=status.HTTP_200_OK)
