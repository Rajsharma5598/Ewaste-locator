from django.db import models
from django.contrib.auth.models import User

class WasteFacility(models.Model):
    FACILITY_TYPES = [
        ('drop_off', 'Drop-off Point'),
        ('collection', 'Collection Center'),
        ('recycling', 'Recycling Facility'),
        ('retail', 'Retail Store'),
    ]
    
    name = models.CharField(max_length=200)
    facility_type = models.CharField(max_length=20, choices=FACILITY_TYPES)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='USA')
    
    # Location coordinates
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    
    # Operating hours
    operating_hours = models.TextField(blank=True, help_text="Enter operating hours details")
    
    # Accepted materials
    accepted_materials = models.TextField(blank=True, help_text="List of accepted e-waste materials")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.get_facility_type_display()}"
    
    class Meta:
        verbose_name_plural = "Waste Facilities"
        ordering = ['name']

class FacilityReview(models.Model):
    facility = models.ForeignKey(WasteFacility, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review for {self.facility.name} by {self.user.username}"