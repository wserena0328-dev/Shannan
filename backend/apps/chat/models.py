"""
聊天模型
"""
from django.db import models
from django.conf import settings
from apps.orders.models import Order


class ChatRoom(models.Model):
    """
    聊天室
    """
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='chat_room',
        verbose_name='订单'
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_rooms',
        verbose_name='客户'
    )
    service_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='service_rooms',
        verbose_name='客服'
    )

    is_active = models.BooleanField(default=True, verbose_name='是否激活')
    last_message_at = models.DateTimeField(null=True, blank=True, verbose_name='最后消息时间')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'chat_rooms'
        verbose_name = '聊天室'
        verbose_name_plural = verbose_name
        ordering = ['-last_message_at', '-created_at']

    def __str__(self):
        return f"聊天室 - 订单{self.order.order_no}"


class Message(models.Model):
    """
    消息
    """
    MESSAGE_TYPE_CHOICES = (
        ('text', '文本'),
        ('image', '图片'),
        ('file', '文件'),
        ('system', '系统消息'),
    )

    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='聊天室'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='发送者'
    )

    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPE_CHOICES,
        default='text',
        verbose_name='消息类型'
    )
    content = models.TextField(verbose_name='消息内容')
    file = models.FileField(
        upload_to='chat_files/%Y/%m/%d/',
        null=True,
        blank=True,
        verbose_name='附件'
    )

    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    read_at = models.DateTimeField(null=True, blank=True, verbose_name='阅读时间')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发送时间')

    class Meta:
        db_table = 'messages'
        verbose_name = '消息'
        verbose_name_plural = verbose_name
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # 更新聊天室最后消息时间
        self.room.last_message_at = self.created_at
        self.room.save()
