"""
聊天管理后台
"""
from django.contrib import admin
from .models import ChatRoom, Message


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'customer', 'service_staff', 'is_active',
        'last_message_at', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['order__order_no', 'customer__username']
    raw_id_fields = ['order', 'customer', 'service_staff']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = [
        'room', 'sender', 'message_type', 'content',
        'is_read', 'created_at'
    ]
    list_filter = ['message_type', 'is_read', 'created_at']
    search_fields = ['content', 'sender__username']
    raw_id_fields = ['room', 'sender']
