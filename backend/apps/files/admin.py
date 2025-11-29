"""
文件管理后台
"""
from django.contrib import admin
from .models import OrderFile, ChunkedUpload


@admin.register(OrderFile)
class OrderFileAdmin(admin.ModelAdmin):
    list_display = [
        'file_name', 'order', 'file_type', 'file_size_display',
        'uploader', 'created_at'
    ]
    list_filter = ['file_type', 'created_at']
    search_fields = ['file_name', 'order__order_no', 'uploader__username']
    readonly_fields = ['file_name', 'file_size', 'file_ext', 'created_at']


@admin.register(ChunkedUpload)
class ChunkedUploadAdmin(admin.ModelAdmin):
    list_display = [
        'upload_id', 'file_name', 'user', 'status',
        'progress', 'created_at', 'completed_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['upload_id', 'file_name', 'user__username']
    readonly_fields = ['upload_id', 'created_at', 'updated_at', 'completed_at']

    def progress(self, obj):
        return f"{obj.progress:.2f}%"
    progress.short_description = '进度'
