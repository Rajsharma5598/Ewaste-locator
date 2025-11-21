from django.contrib import admin
from .models import WasteFacility, FacilityReview

@admin.register(WasteFacility)
class WasteFacilityAdmin(admin.ModelAdmin):
    list_display = ['name', 'facility_type', 'city', 'state', 'is_active']
    list_filter = ['facility_type', 'city', 'state', 'is_active']
    search_fields = ['name', 'address', 'city']
    list_editable = ['is_active']

@admin.register(FacilityReview)
class FacilityReviewAdmin(admin.ModelAdmin):
    list_display = ['facility', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['facility__name', 'user__username']