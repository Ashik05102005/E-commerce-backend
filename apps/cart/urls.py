from django.urls import path 
from .views import CartListAPIView , CartItemCreateAPIView


urlpatterns = [
    path('' ,CartListAPIView.as_view() , name='cart_list' ),
    path('items/add/' , CartItemCreateAPIView.as_view() , name='cart_item_add')
]