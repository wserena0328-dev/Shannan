"""
服务序列化器
"""
from rest_framework import serializers
from .models import ServiceCategory, Service, PriceRule


class PriceRuleSerializer(serializers.ModelSerializer):
    """价格规则序列化器"""

    class Meta:
        model = PriceRule
        fields = ['id', 'min_quantity', 'max_quantity', 'price']


class ServiceSerializer(serializers.ModelSerializer):
    """服务序列化器"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    price_rules = PriceRuleSerializer(many=True, read_only=True)

    class Meta:
        model = Service
        fields = [
            'id', 'category', 'category_name', 'name', 'description',
            'price', 'unit', 'image', 'processing_time', 'features',
            'requirements', 'price_rules', 'is_active', 'created_at'
        ]


class ServiceCategorySerializer(serializers.ModelSerializer):
    """服务分类序列化器"""
    services = ServiceSerializer(many=True, read_only=True)
    service_count = serializers.IntegerField(
        source='services.count',
        read_only=True
    )

    class Meta:
        model = ServiceCategory
        fields = [
            'id', 'name', 'description', 'icon', 'order',
            'is_active', 'service_count', 'services'
        ]
