
from django.urls import path

from .views import (
    BookCreateAPIView,
    BookListAPIView,
    BookDeleteAPIView,
    BookDetailAPIView,
    BookUpdateAPIView,
)

urlpatterns = [
    path('', BookListAPIView.as_view(), name='book_list'),
    path('create/', BookCreateAPIView.as_view(), name='book_create'),
    path('<uuid:pk>/', BookDetailAPIView.as_view(), name='book_detail'),
    path('<uuid:pk>/update/', BookUpdateAPIView.as_view(), name='book_update'),
    path('<uuid:pk>/delete/', BookDeleteAPIView.as_view(), name='book_delete'),
]
