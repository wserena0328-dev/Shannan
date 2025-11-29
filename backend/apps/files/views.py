"""
文件视图
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.files.base import ContentFile
from django.utils import timezone
import os
import uuid
import hashlib
from .models import OrderFile, ChunkedUpload
from .serializers import (
    OrderFileSerializer,
    ChunkedUploadSerializer,
    InitiateUploadSerializer,
    UploadChunkSerializer
)
from apps.orders.models import Order


class OrderFileViewSet(viewsets.ModelViewSet):
    """
    订单文件管理视图集
    """
    serializer_class = OrderFileSerializer
    filterset_fields = ['order', 'file_type']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin':
            return OrderFile.objects.all()
        else:
            # 只能查看自己订单的文件
            return OrderFile.objects.filter(order__user=user)

    def perform_create(self, serializer):
        serializer.save(uploader=self.request.user)

    @action(detail=False, methods=['post'])
    def initiate_upload(self, request):
        """
        初始化分片上传
        """
        serializer = InitiateUploadSerializer(data=request.data)
        if serializer.is_valid():
            # 验证订单权限
            order_id = serializer.validated_data['order_id']
            try:
                order = Order.objects.get(id=order_id)
                if request.user.user_type != 'admin' and order.user != request.user:
                    return Response(
                        {'error': '无权限操作此订单'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except Order.DoesNotExist:
                return Response(
                    {'error': '订单不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # 创建分片上传记录
            file_size = serializer.validated_data['file_size']
            chunk_size = serializer.validated_data['chunk_size']
            total_chunks = (file_size + chunk_size - 1) // chunk_size

            upload_id = str(uuid.uuid4())
            chunked_upload = ChunkedUpload.objects.create(
                upload_id=upload_id,
                file_name=serializer.validated_data['file_name'],
                file_size=file_size,
                chunk_size=chunk_size,
                total_chunks=total_chunks,
                user=request.user,
                order=order
            )

            return Response({
                'upload_id': upload_id,
                'chunk_size': chunk_size,
                'total_chunks': total_chunks
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def upload_chunk(self, request):
        """
        上传文件分片
        """
        serializer = UploadChunkSerializer(data=request.data)
        if serializer.is_valid():
            upload_id = serializer.validated_data['upload_id']
            chunk_number = serializer.validated_data['chunk_number']
            chunk_data = serializer.validated_data['chunk_data']

            try:
                chunked_upload = ChunkedUpload.objects.get(upload_id=upload_id)

                # 验证权限
                if chunked_upload.user != request.user:
                    return Response(
                        {'error': '无权限'},
                        status=status.HTTP_403_FORBIDDEN
                    )

                # 保存分片到临时目录
                if not chunked_upload.temp_path:
                    temp_dir = os.path.join('media', 'temp', upload_id)
                    os.makedirs(temp_dir, exist_ok=True)
                    chunked_upload.temp_path = temp_dir
                    chunked_upload.save()

                chunk_path = os.path.join(chunked_upload.temp_path, f'chunk_{chunk_number}')
                with open(chunk_path, 'wb+') as destination:
                    for chunk in chunk_data.chunks():
                        destination.write(chunk)

                # 记录已上传分片
                uploaded_chunks = chunked_upload.uploaded_chunks
                if chunk_number not in uploaded_chunks:
                    uploaded_chunks.append(chunk_number)
                    chunked_upload.uploaded_chunks = uploaded_chunks
                    chunked_upload.save()

                # 检查是否所有分片都已上传
                if len(uploaded_chunks) == chunked_upload.total_chunks:
                    self._merge_chunks(chunked_upload)

                return Response({
                    'progress': chunked_upload.progress,
                    'uploaded_chunks': len(uploaded_chunks),
                    'total_chunks': chunked_upload.total_chunks
                })

            except ChunkedUpload.DoesNotExist:
                return Response(
                    {'error': '上传记录不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def _merge_chunks(self, chunked_upload):
        """
        合并所有分片
        """
        # 创建最终文件
        final_path = os.path.join('order_files', str(chunked_upload.order.id), chunked_upload.file_name)
        final_dir = os.path.dirname(os.path.join('media', final_path))
        os.makedirs(final_dir, exist_ok=True)

        final_file_path = os.path.join('media', final_path)

        # 合并分片
        with open(final_file_path, 'wb') as final_file:
            for i in range(chunked_upload.total_chunks):
                chunk_path = os.path.join(chunked_upload.temp_path, f'chunk_{i}')
                with open(chunk_path, 'rb') as chunk_file:
                    final_file.write(chunk_file.read())
                os.remove(chunk_path)  # 删除分片

        # 删除临时目录
        os.rmdir(chunked_upload.temp_path)

        # 创建OrderFile记录
        order_file = OrderFile.objects.create(
            order=chunked_upload.order,
            file_type='source',
            file=final_path,
            uploader=chunked_upload.user
        )

        # 更新上传记录
        chunked_upload.status = 'completed'
        chunked_upload.completed_at = timezone.now()
        chunked_upload.final_file = order_file
        chunked_upload.save()

    @action(detail=False, methods=['get'])
    def upload_status(self, request):
        """
        查询上传状态
        """
        upload_id = request.query_params.get('upload_id')
        if not upload_id:
            return Response(
                {'error': '缺少upload_id参数'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            chunked_upload = ChunkedUpload.objects.get(upload_id=upload_id)
            serializer = ChunkedUploadSerializer(chunked_upload)
            return Response(serializer.data)
        except ChunkedUpload.DoesNotExist:
            return Response(
                {'error': '上传记录不存在'},
                status=status.HTTP_404_NOT_FOUND
            )
