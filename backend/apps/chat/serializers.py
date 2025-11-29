"""
聊天序列化器
"""
from rest_framework import serializers
from .models import ChatRoom, Message


class MessageSerializer(serializers.ModelSerializer):
    """消息序列化器"""
    sender_name = serializers.CharField(source='sender.username', read_only=True)
    message_type_display = serializers.CharField(source='get_message_type_display', read_only=True)

    class Meta:
        model = Message
        fields = [
            'id', 'room', 'sender', 'sender_name', 'message_type',
            'message_type_display', 'content', 'file', 'is_read',
            'read_at', 'created_at'
        ]
        read_only_fields = ['sender', 'is_read', 'read_at']


class ChatRoomSerializer(serializers.ModelSerializer):
    """聊天室序列化器"""
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    service_staff_name = serializers.CharField(source='service_staff.username', read_only=True)
    order_no = serializers.CharField(source='order.order_no', read_only=True)
    unread_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = [
            'id', 'order', 'order_no', 'customer', 'customer_name',
            'service_staff', 'service_staff_name', 'is_active',
            'last_message_at', 'unread_count', 'last_message', 'created_at'
        ]

    def get_unread_count(self, obj):
        """获取未读消息数"""
        request = self.context.get('request')
        if request and request.user:
            return obj.messages.filter(is_read=False).exclude(sender=request.user).count()
        return 0

    def get_last_message(self, obj):
        """获取最后一条消息"""
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content,
                'sender_name': last_msg.sender.username,
                'created_at': last_msg.created_at
            }
        return None
