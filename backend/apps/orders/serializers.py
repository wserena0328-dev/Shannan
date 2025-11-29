"""
订单序列化器
"""
from rest_framework import serializers
from .models import Order, OrderStatusLog
from apps.services.serializers import ServiceSerializer


class OrderStatusLogSerializer(serializers.ModelSerializer):
    """订单状态日志序列化器"""
    operator_name = serializers.CharField(source='operator.username', read_only=True)

    class Meta:
        model = OrderStatusLog
        fields = ['id', 'from_status', 'to_status', 'operator_name', 'notes', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    """订单序列化器"""
    service_detail = ServiceSerializer(source='service', read_only=True)
    user_name = serializers.CharField(source='user.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_logs = OrderStatusLogSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_no', 'user', 'user_name', 'service', 'service_detail',
            'quantity', 'unit_price', 'total_price', 'status', 'status_display',
            'payment_method', 'payment_method_display', 'requirements', 'notes',
            'admin_notes', 'paid_at', 'processing_started_at', 'completed_at',
            'expected_delivery_at', 'status_logs', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'order_no', 'user', 'unit_price', 'total_price',
            'paid_at', 'processing_started_at', 'completed_at'
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    """创建订单序列化器"""

    class Meta:
        model = Order
        fields = ['service', 'quantity', 'requirements', 'notes', 'payment_method']

    def validate(self, attrs):
        service = attrs['service']
        quantity = attrs['quantity']

        # 查找适用的价格规则
        from django.db.models import Q
        price_rule = service.price_rules.filter(
            min_quantity__lte=quantity
        ).filter(
            Q(max_quantity__gte=quantity) | Q(max_quantity__isnull=True)
        ).first()

        if price_rule:
            unit_price = price_rule.price
        else:
            unit_price = service.price

        attrs['unit_price'] = unit_price
        attrs['total_price'] = unit_price * quantity

        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user

        # 如果是月结，直接标记为已支付
        if validated_data.get('payment_method') == 'monthly':
            validated_data['status'] = 'paid'
            from django.utils import timezone
            validated_data['paid_at'] = timezone.now()

        return super().create(validated_data)


class UpdateOrderStatusSerializer(serializers.Serializer):
    """更新订单状态序列化器"""
    status = serializers.ChoiceField(choices=Order.STATUS_CHOICES)
    notes = serializers.CharField(required=False, allow_blank=True)
