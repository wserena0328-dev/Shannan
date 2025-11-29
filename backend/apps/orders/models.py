"""
订单模型
"""
from django.db import models
from django.conf import settings
from apps.services.models import Service
import uuid


class Order(models.Model):
    """
    订单模型
    """
    STATUS_CHOICES = (
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('processing', '制作中'),
        ('feedback', '待反馈'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    )

    PAYMENT_METHOD_CHOICES = (
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
        ('monthly', '月结'),
    )

    order_no = models.CharField(
        max_length=64,
        unique=True,
        default=uuid.uuid4,
        verbose_name='订单号'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='用户'
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='orders',
        verbose_name='服务项目'
    )

    quantity = models.IntegerField(default=1, verbose_name='数量')
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='单价')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='总价')

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='订单状态'
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        null=True,
        blank=True,
        verbose_name='支付方式'
    )

    # 订单详情
    requirements = models.TextField(blank=True, verbose_name='客户需求')
    notes = models.TextField(blank=True, verbose_name='备注')
    admin_notes = models.TextField(blank=True, verbose_name='管理员备注')

    # 时间相关
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='支付时间')
    processing_started_at = models.DateTimeField(null=True, blank=True, verbose_name='开始制作时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')
    expected_delivery_at = models.DateTimeField(null=True, blank=True, verbose_name='预计交付时间')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'orders'
        verbose_name = '订单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"订单 {self.order_no} - {self.user.username}"

    def save(self, *args, **kwargs):
        if not self.order_no:
            self.order_no = self.generate_order_no()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_order_no():
        """生成订单号"""
        import time
        timestamp = int(time.time() * 1000)
        random_str = str(uuid.uuid4().hex)[:8].upper()
        return f"ORD{timestamp}{random_str}"


class OrderStatusLog(models.Model):
    """
    订单状态变更日志
    """
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_logs',
        verbose_name='订单'
    )
    from_status = models.CharField(max_length=20, verbose_name='原状态')
    to_status = models.CharField(max_length=20, verbose_name='新状态')
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='操作人'
    )
    notes = models.TextField(blank=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='变更时间')

    class Meta:
        db_table = 'order_status_logs'
        verbose_name = '订单状态日志'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_no}: {self.from_status} -> {self.to_status}"
