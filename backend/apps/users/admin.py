"""
用户管理后台
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'phone', 'user_type', 'payment_type', 'created_at']
    list_filter = ['user_type', 'payment_type', 'is_active']
    search_fields = ['username', 'email', 'phone', 'company_name']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('扩展信息', {
            'fields': ('user_type', 'phone', 'company_name', 'payment_type', 'credit_limit', 'avatar')
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('扩展信息', {
            'fields': ('user_type', 'phone', 'company_name', 'payment_type')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'contact_person', 'contact_phone', 'verified', 'created_at']
    list_filter = ['verified']
    search_fields = ['user__username', 'contact_person', 'contact_phone']
