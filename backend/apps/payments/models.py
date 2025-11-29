"""
支付模型
"""
from django.db import models
from django.conf import settings
from apps.orders.models import Order


class Payment(models.Model):
    """
    支付记录
    """
    PAYMENT_METHOD_CHOICES = (
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
    )

    STATUS_CHOICES = (
        ('pending', '待支付'),
        ('processing', '处理中'),
        ('success', '支付成功'),
        ('failed', '支付失败'),
        ('refunded', '已退款'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='订单'
    )
    payment_no = models.CharField(max_length=64, unique=True, verbose_name='支付单号')
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        verbose_name='支付方式'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='支付金额')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='支付状态'
    )

    # 第三方支付信息
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='第三方交易号'
    )
    trade_no = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='第三方订单号'
    )

    # 支付URL
    payment_url = models.TextField(blank=True, verbose_name='支付链接')
    qr_code = models.TextField(blank=True, verbose_name='二维码内容')

    # 回调信息
    callback_data = models.JSONField(null=True, blank=True, verbose_name='回调数据')

    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='支付时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'payments'
        verbose_name = '支付记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"支付 {self.payment_no} - {self.get_payment_method_display()}"

    def save(self, *args, **kwargs):
        if not self.payment_no:
            self.payment_no = self.generate_payment_no()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_payment_no():
        """生成支付单号"""
        import time
        import uuid
        timestamp = int(time.time() * 1000)
        random_str = str(uuid.uuid4().hex)[:8].upper()
        return f"PAY{timestamp}{random_str}"


class Refund(models.Model):
    """
    退款记录
    """
    STATUS_CHOICES = (
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('success', '退款成功'),
        ('failed', '退款失败'),
    )

    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='refunds',
        verbose_name='支付记录'
    )
    refund_no = models.CharField(max_length=64, unique=True, verbose_name='退款单号')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='退款金额')
    reason = models.TextField(verbose_name='退款原因')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='退款状态'
    )

    # 第三方退款信息
    refund_id = models.CharField(max_length=100, blank=True, verbose_name='第三方退款号')

    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='操作人'
    )

    refunded_at = models.DateTimeField(null=True, blank=True, verbose_name='退款时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'refunds'
        verbose_name = '退款记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"退款 {self.refund_no}"

    def save(self, *args, **kwargs):
        if not self.refund_no:
            self.refund_no = self.generate_refund_no()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_refund_no():
        """生成退款单号"""
        import time
        import uuid
        timestamp = int(time.time() * 1000)
        random_str = str(uuid.uuid4().hex)[:8].upper()
        return f"REF{timestamp}{random_str}"
