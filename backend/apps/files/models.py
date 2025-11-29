"""
文件模型
"""
from django.db import models
from django.conf import settings
from apps.orders.models import Order
import os


class OrderFile(models.Model):
    """
    订单文件
    """
    FILE_TYPE_CHOICES = (
        ('source', '源文件'),
        ('product', '成品文件'),
        ('attachment', '附件'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='files',
        verbose_name='订单'
    )
    file_type = models.CharField(
        max_length=20,
        choices=FILE_TYPE_CHOICES,
        default='source',
        verbose_name='文件类型'
    )
    file = models.FileField(upload_to='order_files/%Y/%m/%d/', verbose_name='文件')
    file_name = models.CharField(max_length=255, verbose_name='文件名')
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    file_ext = models.CharField(max_length=10, blank=True, verbose_name='文件扩展名')

    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='上传者'
    )
    description = models.TextField(blank=True, verbose_name='文件描述')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')

    class Meta:
        db_table = 'order_files'
        verbose_name = '订单文件'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_no} - {self.file_name}"

    def save(self, *args, **kwargs):
        if self.file:
            self.file_name = os.path.basename(self.file.name)
            self.file_size = self.file.size
            self.file_ext = os.path.splitext(self.file_name)[1].lower()
        super().save(*args, **kwargs)

    @property
    def file_size_display(self):
        """格式化文件大小显示"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"


class ChunkedUpload(models.Model):
    """
    分片上传记录
    """
    upload_id = models.CharField(max_length=64, unique=True, verbose_name='上传ID')
    file_name = models.CharField(max_length=255, verbose_name='文件名')
    file_size = models.BigIntegerField(verbose_name='文件大小')
    chunk_size = models.IntegerField(default=2097152, verbose_name='分片大小')  # 2MB
    total_chunks = models.IntegerField(verbose_name='总分片数')
    uploaded_chunks = models.JSONField(default=list, verbose_name='已上传分片')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='用户'
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='关联订单'
    )

    status = models.CharField(
        max_length=20,
        choices=(
            ('uploading', '上传中'),
            ('completed', '已完成'),
            ('failed', '失败'),
        ),
        default='uploading',
        verbose_name='状态'
    )

    temp_path = models.CharField(max_length=500, blank=True, verbose_name='临时文件路径')
    final_file = models.ForeignKey(
        OrderFile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='最终文件'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='完成时间')

    class Meta:
        db_table = 'chunked_uploads'
        verbose_name = '分片上传'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.file_name} - {self.get_status_display()}"

    @property
    def progress(self):
        """上传进度百分比"""
        if self.total_chunks == 0:
            return 0
        return (len(self.uploaded_chunks) / self.total_chunks) * 100
