"""
服务模型
"""
from django.db import models


class ServiceCategory(models.Model):
    """
    服务分类
    """
    name = models.CharField(max_length=100, verbose_name='分类名称')
    description = models.TextField(blank=True, verbose_name='描述')
    icon = models.ImageField(upload_to='categories/', null=True, blank=True, verbose_name='图标')
    order = models.IntegerField(default=0, verbose_name='排序')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'service_categories'
        verbose_name = '服务分类'
        verbose_name_plural = verbose_name
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.name


class Service(models.Model):
    """
    服务项目
    """
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name='services',
        verbose_name='服务分类'
    )
    name = models.CharField(max_length=200, verbose_name='服务名称')
    description = models.TextField(verbose_name='服务描述')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='价格')
    unit = models.CharField(max_length=20, default='件', verbose_name='单位')
    image = models.ImageField(upload_to='services/', null=True, blank=True, verbose_name='服务图片')

    # 服务时效
    processing_time = models.IntegerField(
        default=3,
        help_text='单位：天',
        verbose_name='处理时长'
    )

    # 服务详情
    features = models.JSONField(default=list, blank=True, verbose_name='服务特点')
    requirements = models.TextField(blank=True, verbose_name='客户需提供')

    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    order = models.IntegerField(default=0, verbose_name='排序')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'services'
        verbose_name = '服务项目'
        verbose_name_plural = verbose_name
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.name} - ¥{self.price}/{self.unit}"


class PriceRule(models.Model):
    """
    价格规则（阶梯价格）
    """
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='price_rules',
        verbose_name='服务'
    )
    min_quantity = models.IntegerField(verbose_name='最小数量')
    max_quantity = models.IntegerField(null=True, blank=True, verbose_name='最大数量')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='单价')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'price_rules'
        verbose_name = '价格规则'
        verbose_name_plural = verbose_name
        ordering = ['min_quantity']

    def __str__(self):
        if self.max_quantity:
            return f"{self.service.name}: {self.min_quantity}-{self.max_quantity} ¥{self.price}"
        return f"{self.service.name}: {self.min_quantity}+ ¥{self.price}"
