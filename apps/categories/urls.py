"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path
from .views import (CategoryListAPIView , CategoryDetailAPIView , CategoryCreateAPIView ,
                    CategoryDeleteAPIView , CategoryUpdateAPIView)

urlpatterns = [
    path('',CategoryListAPIView.as_view() , name='category_list'),
    path('create/', CategoryCreateAPIView.as_view(), name='category_create'),
    path('<uuid:pk>/', CategoryDetailAPIView.as_view() ,name='category_detail' ),
    path('<uuid:pk>/update/', CategoryUpdateAPIView.as_view(), name='category_update'),
    path('<uuid:pk>/delete/', CategoryDeleteAPIView.as_view(), name='category_delete'),
]