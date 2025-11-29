"""
服务视图
"""
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ServiceCategory, Service
from .serializers import ServiceCategorySerializer, ServiceSerializer


class ServiceCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    服务分类视图集（只读）
    """
    queryset = ServiceCategory.objects.filter(is_active=True)
    serializer_class = ServiceCategorySerializer
    permission_classes = [permissions.AllowAny]


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    """
    服务项目视图集（只读）
    """
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['category']
    search_fields = ['name', 'description']

    @action(detail=True, methods=['get'])
    def calculate_price(self, request, pk=None):
        """
        计算价格
        """
        service = self.get_object()
        quantity = int(request.query_params.get('quantity', 1))

        # 查找适用的价格规则
        price_rule = service.price_rules.filter(
            min_quantity__lte=quantity
        ).filter(
            models.Q(max_quantity__gte=quantity) | models.Q(max_quantity__isnull=True)
        ).first()

        if price_rule:
            unit_price = price_rule.price
        else:
            unit_price = service.price

        total_price = unit_price * quantity

        return Response({
            'service_id': service.id,
            'service_name': service.name,
            'quantity': quantity,
            'unit_price': unit_price,
            'total_price': total_price,
            'unit': service.unit
        })
