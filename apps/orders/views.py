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
from apps.payments.models import Payment , PaymentStatus

class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=CreateOrderSerializer,
        responses={201: OrderSerializer}
    )
    def post(self, request):

        serializer = CreateOrderSerializer(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(raise_exception=True)
        address = serializer.validated_data['address']

        with transaction.atomic():

            # 1. Lock the user's cart
            cart = Cart.objects.select_for_update().filter(
                user=request.user
            ).first()

            if not cart:
                return Response(
                    {'message': 'Your cart is empty.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 2. Get and lock cart items
            cart_items = list(
                cart.cart_items.select_for_update().all()
            )

            if not cart_items:
                return Response(
                    {'message': 'Your cart is empty.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # 3. Lock all relevant books
            book_ids = [item.book_id for item in cart_items]

            books = Book.objects.select_for_update().filter(
                id__in=book_ids
            ).order_by('id')

            book_map = {book.id: book for book in books}

            # 4. Check stock and calculate subtotal
            subtotal = Decimal('0.00')

            for item in cart_items:

                book = book_map.get(item.book_id)

                if not book or item.quantity > book.stock:
                    return Response(
                        {
                            'message': (
                                f'Insufficient stock for '
                                f'{book.title if book else "a book in your cart"}'
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                subtotal += book.price * item.quantity

            # 5. Create the order
            shipping_fee = Decimal('50.00')
            discount = Decimal('0.00')

            order = Order.objects.create(
                user=request.user,
                address=address,
                order_number=f"INK-{uuid.uuid4().hex[:10].upper()}",
                status=OrderStatus.PENDING,

                full_name=address.full_name,
                phone=address.phone,
                address_line=address.address_line,
                city=address.city,
                state=address.state,
                postal_code=address.postal_code,
                country=address.country,

                subtotal=subtotal,
                shipping_fee=shipping_fee,
                discount=discount,
                total_amount=subtotal + shipping_fee - discount
            )

            # 6. Create order items and reduce stock
            for item in cart_items:

                book = book_map[item.book_id]

                OrderItem.objects.create(
                    order=order,
                    book=book,
                    book_title=book.title,
                    price_at_purchase=book.price,
                    quantity=item.quantity
                )

                book.stock -= item.quantity
                book.save(update_fields=['stock'])

            # 7. Clear the cart
            cart.cart_items.all().delete()

        # 8. Return the created order
        response_serializer = OrderSerializer(
            order,
            context={'request': request}
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
        

class OrderListAPIView(ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status']
    search_fields = ['order_number']
    ordering_fields = ['created_at' , 'total_amount']

    def get_queryset(self):
        return Order.objects.filter(user = self.request.user).select_related('address').prefetch_related('order_items__book__category')

class OrderDetailAPIView(RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]


    def get_queryset(self):
        return Order.objects.filter(
            user = self.request.user
        ).select_related('address').prefetch_related('order_items__book__category')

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
    def patch(self, request, pk):

        with transaction.atomic():
            try:
                order = Order.objects.select_for_update().get(id=pk)

            except Order.DoesNotExist:
                return Response(
                    {"message": "Order does not exist"},
                    status=status.HTTP_404_NOT_FOUND
                )

            serializer = OrderStatusUpdateSerializer(
                order,
                data=request.data,
                partial=True
            )

            serializer.is_valid(raise_exception=True)
            serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

class CancelOrderAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self , request , order_id):

        with transaction.atomic() :
            # Find and lock the user's order
            order = Order.objects.select_for_update().filter(
                id = order_id ,
                user = request.user
            ).first()

            if not order :
                return Response(
                    {'message' : 'Order not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            # Check whether the order can be cancelled
            if order.status != OrderStatus.PENDING:
                return Response(
                    {'message': 'This order cannot be cancelled.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Prevent cancellation of a paid order
            if Payment.objects.filter(order=order,status=PaymentStatus.SUCCESS).exists():
                return Response(
                    {'message': 'Paid orders cannot be cancelled using this API.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # get order items 
            order_items = list(OrderItem.objects.filter(order = order))

            # Lock the related books 
            book_ids = [item.book_id for item in order_items]

            books = Book.objects.select_for_update().filter(
                id__in = book_ids).order_by('id')

            book_map = {book.id : book for book in books}

            # restore books 
            for item in order_items :
                book = book_map.get(item.book_id)

                if book:
                    book.stock += item.quantity

                    book.save(update_fields=['stock'])

            # update order status 
            order.status = OrderStatus.CANCELLED

            order.save(update_fields=['status', 'updated_at'])

            return Response(
            {
                'message': 'Order cancelled successfully. Stock restored.',
               'order_number': order.order_number,
                'status': order.status
            },
            status=status.HTTP_200_OK
        )


            
