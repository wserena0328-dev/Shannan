"""
服务管理后台
"""
from django.contrib import admin
from .models import ServiceCategory, Service, PriceRule


class PriceRuleInline(admin.TabularInline):
    model = PriceRule
    extra = 1


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'unit', 'processing_time', 'is_active', 'created_at']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']
    inlines = [PriceRuleInline]


@admin.register(PriceRule)
class PriceRuleAdmin(admin.ModelAdmin):
    list_display = ['service', 'min_quantity', 'max_quantity', 'price', 'created_at']
    list_filter = ['service']
