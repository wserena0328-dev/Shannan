"""
WebSocket消费者
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):
    """
    聊天WebSocket消费者
    """

    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'

        # 加入聊天室组
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # 离开聊天室组
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """接收消息"""
        data = json.loads(text_data)
        message_type = data.get('type', 'text')
        content = data.get('content', '')

        # 保存消息到数据库
        message = await self.save_message(
            room_id=self.room_id,
            sender=self.scope['user'],
            message_type=message_type,
            content=content
        )

        # 广播消息到聊天室
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': {
                    'id': message.id,
                    'sender_id': message.sender.id,
                    'sender_name': message.sender.username,
                    'message_type': message.message_type,
                    'content': message.content,
                    'created_at': message.created_at.isoformat()
                }
            }
        )

    async def chat_message(self, event):
        """发送消息到WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message']
        }))

    @database_sync_to_async
    def save_message(self, room_id, sender, message_type, content):
        """保存消息到数据库"""
        from .models import ChatRoom, Message

        room = ChatRoom.objects.get(id=room_id)
        message = Message.objects.create(
            room=room,
            sender=sender,
            message_type=message_type,
            content=content
        )
        return message


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    通知WebSocket消费者
    """

    async def connect(self):
        self.user = self.scope['user']
        self.user_group_name = f'user_{self.user.id}'

        # 加入用户通知组
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # 离开用户通知组
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )

    async def notification(self, event):
        """发送通知到WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'data': event['data']
        }))
