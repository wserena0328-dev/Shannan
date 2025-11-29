"""
支付序列化器
"""
from rest_framework import serializers
from .models import Payment, Refund


class PaymentSerializer(serializers.ModelSerializer):
    """支付序列化器"""
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order', 'payment_no', 'payment_method', 'payment_method_display',
            'amount', 'status', 'status_display', 'payment_url', 'qr_code',
            'transaction_id', 'trade_no', 'paid_at', 'created_at'
        ]
        read_only_fields = [
            'payment_no', 'payment_url', 'qr_code', 'transaction_id',
            'trade_no', 'paid_at'
        ]


class CreatePaymentSerializer(serializers.Serializer):
    """创建支付序列化器"""
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=Payment.PAYMENT_METHOD_CHOICES)


class RefundSerializer(serializers.ModelSerializer):
    """退款序列化器"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)

    class Meta:
        model = Refund
        fields = [
            'id', 'payment', 'refund_no', 'amount', 'reason',
            'status', 'status_display', 'refund_id', 'operator',
            'operator_name', 'refunded_at', 'created_at'
        ]
        read_only_fields = ['refund_no', 'refund_id', 'refunded_at']
