"""
用户模型
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    扩展用户模型
    """
    USER_TYPE_CHOICES = (
        ('customer', '客户'),
        ('admin', '管理员'),
        ('service', '客服'),
    )

    PAYMENT_TYPE_CHOICES = (
        ('online', '在线支付'),
        ('monthly', '月结'),
    )

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='customer',
        verbose_name='用户类型'
    )
    phone = models.CharField(
        max_length=11,
        unique=True,
        null=True,
        blank=True,
        verbose_name='手机号'
    )
    company_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='公司名称'
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        default='online',
        verbose_name='支付方式'
    )
    credit_limit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='月结额度'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True,
        verbose_name='头像'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class UserProfile(models.Model):
    """
    用户详细信息
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='用户'
    )
    address = models.TextField(blank=True, verbose_name='地址')
    contact_person = models.CharField(max_length=100, blank=True, verbose_name='联系人')
    contact_phone = models.CharField(max_length=20, blank=True, verbose_name='联系电话')
    id_card = models.CharField(max_length=18, blank=True, verbose_name='身份证号')
    business_license = models.FileField(
        upload_to='licenses/',
        null=True,
        blank=True,
        verbose_name='营业执照'
    )
    verified = models.BooleanField(default=False, verbose_name='是否认证')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'user_profiles'
        verbose_name = '用户详细信息'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username}的详细信息"
