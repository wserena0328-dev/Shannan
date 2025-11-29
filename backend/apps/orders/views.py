"""
订单视图
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Order, OrderStatusLog
from .serializers import (
    OrderSerializer,
    OrderCreateSerializer,
    UpdateOrderStatusSerializer
)


class OrderViewSet(viewsets.ModelViewSet):
    """
    订单管理视图集
    """
    serializer_class = OrderSerializer
    filterset_fields = ['status', 'service', 'payment_method']
    search_fields = ['order_no', 'requirements']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin':
            # 管理员可以查看所有订单
            return Order.objects.all()
        else:
            # 客户只能查看自己的订单
            return Order.objects.filter(user=user)

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        更新订单状态
        """
        order = self.get_object()
        serializer = UpdateOrderStatusSerializer(data=request.data)

        if serializer.is_valid():
            old_status = order.status
            new_status = serializer.validated_data['status']
            notes = serializer.validated_data.get('notes', '')

            # 记录状态变更
            OrderStatusLog.objects.create(
                order=order,
                from_status=old_status,
                to_status=new_status,
                operator=request.user,
                notes=notes
            )

            # 更新订单状态
            order.status = new_status

            # 根据状态更新时间字段
            if new_status == 'paid' and not order.paid_at:
                order.paid_at = timezone.now()
            elif new_status == 'processing' and not order.processing_started_at:
                order.processing_started_at = timezone.now()
            elif new_status == 'completed' and not order.completed_at:
                order.completed_at = timezone.now()

            order.save()

            return Response(OrderSerializer(order).data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        订单统计（仅管理员）
        """
        if request.user.user_type != 'admin':
            return Response(
                {'error': '无权限'},
                status=status.HTTP_403_FORBIDDEN
            )

        from django.db.models import Count, Sum
        stats = Order.objects.aggregate(
            total_orders=Count('id'),
            pending_orders=Count('id', filter=models.Q(status='pending')),
            processing_orders=Count('id', filter=models.Q(status='processing')),
            completed_orders=Count('id', filter=models.Q(status='completed')),
            total_revenue=Sum('total_price', filter=models.Q(status__in=['paid', 'processing', 'completed']))
        )

        return Response(stats)
