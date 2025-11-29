"""
支付管理后台
"""
from django.contrib import admin
from .models import Payment, Refund


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'payment_no', 'order', 'payment_method', 'amount',
        'status', 'paid_at', 'created_at'
    ]
    list_filter = ['payment_method', 'status', 'created_at']
    search_fields = ['payment_no', 'order__order_no', 'transaction_id']
    readonly_fields = ['payment_no', 'created_at', 'updated_at']


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = [
        'refund_no', 'payment', 'amount', 'status',
        'operator', 'refunded_at', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['refund_no', 'payment__payment_no']
    readonly_fields = ['refund_no', 'created_at', 'updated_at']
