from django.urls import path
from . import views

urlpatterns = [
    path('locator/', views.facility_locator, name='facility_locator'),
    path('<int:facility_id>/', views.facility_detail, name='facility_detail'),
    path('api/nearest/', views.find_nearest_facilities, name='find_nearest_facilities'),
    path('api/education/<str:content_type>/', views.educational_popup, name='educational_popup'),
]