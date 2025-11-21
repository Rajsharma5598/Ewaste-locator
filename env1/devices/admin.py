from django.contrib import admin
from .models import DeviceCategory, DeviceModel, UserDevice, EducationalContent

@admin.register(DeviceCategory)
class DeviceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']

@admin.register(DeviceModel)
class DeviceModelAdmin(admin.ModelAdmin):
    list_display = ['brand', 'model_name', 'category', 'points_value', 'is_active']
    list_filter = ['category', 'brand', 'is_active']
    search_fields = ['brand', 'model_name', 'model_number']
    list_editable = ['is_active']

@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    list_display = ['user', 'device_model', 'condition', 'recycled_at', 'points_earned']
    list_filter = ['condition', 'recycled_at', 'points_awarded']
    search_fields = ['user__username', 'device_model__brand', 'device_model__model_name']

@admin.register(EducationalContent)
class EducationalContentAdmin(admin.ModelAdmin):
    list_display = ['title', 'content_type', 'is_active']
    list_filter = ['content_type', 'is_active']
    search_fields = ['title', 'content']