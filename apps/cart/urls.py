from django.urls import path 
from .views import CartListAPIView , CartItemCreateAPIView , CartItemUpdateAPIView , CartItemDeleteAPIView


urlpatterns = [
    path('' ,CartListAPIView.as_view() , name='cart_list' ),
    path('items/add/' , CartItemCreateAPIView.as_view() , name='cart_item_add'),
    path('items/<uuid:pk>/update/' , CartItemUpdateAPIView.as_view() , name='cart_item_update'),
    path('items/<uuid:pk>/delete/' , CartItemDeleteAPIView.as_view() , name='cart_item_delete'),
]