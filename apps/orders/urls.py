from django.urls import path
from .views import (CheckoutAPIView , OrderListAPIView , OrderDetailAPIView ,
                    OrderCancelAPIView , OrderStatusUpdateAPIView )

urlpatterns = [
    path('',OrderListAPIView.as_view() ,name='order_list' ),
    path('<uuid:pk>/',OrderDetailAPIView.as_view() , name='order-detail'),
    path('checkout/' ,CheckoutAPIView.as_view() , name='checkout' ),
    path('<uuid:pk>/cancel/' , OrderCancelAPIView.as_view() , name='order-cancel') ,
    path('<uuid:pk>/status/',OrderStatusUpdateAPIView.as_view(),name='order-status-update') ,
]
