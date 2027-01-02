from rest_framework import serializers
from apps.books.serializers import BookSerializer
# from apps.books.models import Book
from .models import OrderItem , Order , OrderStatus
from apps.accounts.serializers import AddressSerializer
from apps.accounts.models import Address

class OrderItemSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only = True)
    # book_id = serializers.PrimaryKeyRelatedField(
    #     queryset = Book.objects.filter(is_active = True),
    #     source = 'book' , 
    #     write_only = True
    # )

    class Meta : 
        model = OrderItem
        fields = '__all__'

        extra_kwargs = {
            'id' : {'read_only' : True} , 
            'created_at' : {'read_only' : True} , 
            'book_title' : {'read_only' : True} , 
            'price_at_purchase' : {'read_only' : True} , 
        }
        
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many = True , read_only = True , source = 'order_items')
    address = AddressSerializer(read_only = True)
    # address_id = serializers.PrimaryKeyRelatedField(
    #     queryset=Address.objects.all(),
    #     source='address',
    #     write_only=True
    # )
    # user = serializers.HiddenField(
    #     default = serializers.CurrentUserDefault()
    # )

    class Meta :
        model = Order 
        fields = '__all__'

        extra_kwargs = {
            'id' : {'read_only' : True} , 
            'created_at' : {'read_only' : True} , 
            'updated_at' : {'read_only' : True} , 
            'order_number' : {'read_only' : True} , 
            'status' : {'read_only' : True} , 
            'subtotal': {'read_only': True},
            'shipping_fee': {'read_only': True},
            'discount': {'read_only': True},
            'total_amount': {'read_only': True},
        }

    # def validate_address(self, value):
    #     request = self.context.get('request')

    #     if value.user != request.user :
    #         raise serializers.ValidationError("You cannot use another user's address.")

    #     return value
        

class CreateOrderSerializer(serializers.Serializer):
    address_id = serializers.PrimaryKeyRelatedField(
        queryset = Address.objects.all() ,
        source = 'address'
    )

    def validate_address(self, value):
            request = self.context.get('request')
    
            if value.user != request.user :
                raise serializers.ValidationError("You cannot use another user's address.")

            return value

class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta :
        model = Order
        fields = ['status']

    def validate_status(self , value):
        allowed_transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED],
            OrderStatus.CONFIRMED: [OrderStatus.SHIPPED],
            OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
            OrderStatus.DELIVERED: [],
            OrderStatus.CANCELLED: [],
        }
        current_status = self.instance.status
        allowed = allowed_transitions.get(current_status, [])

        if value not in allowed:
            raise serializers.ValidationError(f"Cannot change status from {current_status} to {value}.")
        return value