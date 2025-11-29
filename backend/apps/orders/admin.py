"""
订单管理后台
"""
from django.contrib import admin
from .models import Order, OrderStatusLog


class OrderStatusLogInline(admin.TabularInline):
    model = OrderStatusLog
    extra = 0
    readonly_fields = ['from_status', 'to_status', 'operator', 'created_at']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_no', 'user', 'service', 'quantity',
        'total_price', 'status', 'payment_method', 'created_at'
    ]
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['order_no', 'user__username', 'service__name']
    readonly_fields = ['order_no', 'created_at', 'updated_at']
    inlines = [OrderStatusLogInline]

    fieldsets = (
        ('基本信息', {
            'fields': ('order_no', 'user', 'service', 'quantity', 'unit_price', 'total_price')
        }),
        ('状态信息', {
            'fields': ('status', 'payment_method', 'paid_at', 'processing_started_at', 'completed_at', 'expected_delivery_at')
        }),
        ('详细信息', {
            'fields': ('requirements', 'notes', 'admin_notes')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(OrderStatusLog)
class OrderStatusLogAdmin(admin.ModelAdmin):
    list_display = ['order', 'from_status', 'to_status', 'operator', 'created_at']
    list_filter = ['from_status', 'to_status', 'created_at']
    search_fields = ['order__order_no']
    readonly_fields = ['created_at']
