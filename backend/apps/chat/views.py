"""
聊天视图
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import ChatRoom, Message
from .serializers import ChatRoomSerializer, MessageSerializer
from apps.orders.models import Order


class ChatRoomViewSet(viewsets.ModelViewSet):
    """
    聊天室管理视图集
    """
    serializer_class = ChatRoomSerializer

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin' or user.user_type == 'service':
            # 管理员和客服可以查看所有聊天室
            return ChatRoom.objects.all()
        else:
            # 客户只能查看自己的聊天室
            return ChatRoom.objects.filter(customer=user)

    @action(detail=False, methods=['post'])
    def get_or_create(self, request):
        """
        获取或创建聊天室
        """
        order_id = request.data.get('order_id')
        if not order_id:
            return Response(
                {'error': '缺少order_id参数'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            order = Order.objects.get(id=order_id)

            # 验证权限
            if request.user.user_type != 'admin' and order.user != request.user:
                return Response(
                    {'error': '无权限访问此订单'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # 获取或创建聊天室
            room, created = ChatRoom.objects.get_or_create(
                order=order,
                defaults={
                    'customer': order.user
                }
            )

            serializer = ChatRoomSerializer(room, context={'request': request})
            return Response(serializer.data)

        except Order.DoesNotExist:
            return Response(
                {'error': '订单不存在'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """
        标记消息为已读
        """
        room = self.get_object()

        # 将对方发送的未读消息标记为已读
        Message.objects.filter(
            room=room,
            is_read=False
        ).exclude(
            sender=request.user
        ).update(
            is_read=True,
            read_at=timezone.now()
        )

        return Response({'message': '已标记为已读'})


class MessageViewSet(viewsets.ModelViewSet):
    """
    消息管理视图集
    """
    serializer_class = MessageSerializer
    filterset_fields = ['room', 'message_type']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin' or user.user_type == 'service':
            return Message.objects.all()
        else:
            return Message.objects.filter(room__customer=user)

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """
        获取未读消息总数
        """
        count = Message.objects.filter(
            room__customer=request.user,
            is_read=False
        ).exclude(
            sender=request.user
        ).count()

        return Response({'unread_count': count})
