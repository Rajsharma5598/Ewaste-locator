from django.urls import path
from . import views

urlpatterns = [
    path('recycling-info/', views.device_recycling_info, name='device_recycling_info'),
    path('<int:device_id>/', views.device_detail, name='device_detail'),
    path('api/add-device/', views.add_user_device, name='add_user_device'),
    path('api/mark-recycled/<int:device_id>/', views.mark_device_recycled, name='mark_device_recycled'),
    path('api/calculate-points/', views.calculate_points, name='calculate_points'),
]