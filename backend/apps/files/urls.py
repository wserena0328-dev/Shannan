"""
文件路由
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderFileViewSet

router = DefaultRouter()
router.register(r'', OrderFileViewSet, basename='file')

urlpatterns = [
    path('', include(router.urls)),
]
