"""
文件序列化器
"""
from rest_framework import serializers
from .models import OrderFile, ChunkedUpload


class OrderFileSerializer(serializers.ModelSerializer):
    """订单文件序列化器"""
    uploader_name = serializers.CharField(source='uploader.username', read_only=True)
    file_url = serializers.SerializerMethodField()
    file_size_display = serializers.ReadOnlyField()

    class Meta:
        model = OrderFile
        fields = [
            'id', 'order', 'file_type', 'file', 'file_url', 'file_name',
            'file_size', 'file_size_display', 'file_ext', 'uploader',
            'uploader_name', 'description', 'created_at'
        ]
        read_only_fields = ['file_name', 'file_size', 'file_ext', 'uploader']

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None


class ChunkedUploadSerializer(serializers.ModelSerializer):
    """分片上传序列化器"""
    progress = serializers.ReadOnlyField()

    class Meta:
        model = ChunkedUpload
        fields = [
            'id', 'upload_id', 'file_name', 'file_size', 'chunk_size',
            'total_chunks', 'uploaded_chunks', 'status', 'progress',
            'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = ['upload_id', 'uploaded_chunks', 'status', 'completed_at']


class InitiateUploadSerializer(serializers.Serializer):
    """初始化上传序列化器"""
    file_name = serializers.CharField(max_length=255)
    file_size = serializers.IntegerField(min_value=1)
    order_id = serializers.IntegerField()
    file_type = serializers.ChoiceField(choices=OrderFile.FILE_TYPE_CHOICES, default='source')
    chunk_size = serializers.IntegerField(default=2097152, min_value=1048576)  # 最小1MB


class UploadChunkSerializer(serializers.Serializer):
    """上传分片序列化器"""
    upload_id = serializers.CharField()
    chunk_number = serializers.IntegerField(min_value=0)
    chunk_data = serializers.FileField()
