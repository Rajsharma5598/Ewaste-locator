from django.db import models
from django.contrib.auth.models import User

class DeviceCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="FontAwesome icon class")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Device Categories"

class DeviceModel(models.Model):
    category = models.ForeignKey(DeviceCategory, on_delete=models.CASCADE)
    brand = models.CharField(max_length=100)
    model_name = models.CharField(max_length=200)
    model_number = models.CharField(max_length=100, blank=True)
    
    # Environmental impact data
    average_weight_kg = models.DecimalField(max_digits=6, decimal_places=3, help_text="Average weight in kilograms")
    
    # Precious metals content (grams)
    gold_content = models.DecimalField(max_digits=8, decimal_places=6, default=0, help_text="Gold content in grams")
    silver_content = models.DecimalField(max_digits=8, decimal_places=6, default=0, help_text="Silver content in grams")
    copper_content = models.DecimalField(max_digits=8, decimal_places=6, default=0, help_text="Copper content in grams")
    palladium_content = models.DecimalField(max_digits=8, decimal_places=6, default=0, help_text="Palladium content in grams")
    
    # Environmental hazards
    hazardous_components = models.TextField(blank=True, help_text="List of hazardous components")
    recycling_instructions = models.TextField(blank=True)
    
    points_value = models.IntegerField(default=0, help_text="Credit points for recycling this device")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.brand} {self.model_name}"
    
    def calculate_points(self):
        """Calculate points based on precious metals content"""
        base_points = 10
        gold_points = float(self.gold_content) * 1000  # 1g gold = 1000 points
        silver_points = float(self.silver_content) * 50  # 1g silver = 50 points
        copper_points = float(self.copper_content) * 5  # 1g copper = 5 points
        return int(base_points + gold_points + silver_points + copper_points)
    
    def save(self, *args, **kwargs):
        self.points_value = self.calculate_points()
        super().save(*args, **kwargs)

class UserDevice(models.Model):
    DEVICE_CONDITION = [
        ('working', 'Working'),
        ('broken', 'Broken but complete'),
        ('parts', 'For parts only'),
        ('unknown', 'Unknown'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    device_model = models.ForeignKey(DeviceModel, on_delete=models.CASCADE)
    condition = models.CharField(max_length=20, choices=DEVICE_CONDITION, default='unknown')
    serial_number = models.CharField(max_length=100, blank=True)
    purchase_year = models.IntegerField(null=True, blank=True)
    
    # Recycling status
    recycled_at = models.DateTimeField(null=True, blank=True)
    recycling_facility = models.ForeignKey('facilities.WasteFacility', on_delete=models.SET_NULL, null=True, blank=True)
    
    points_earned = models.IntegerField(default=0)
    points_awarded = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.device_model} - {self.user.username}"
    
    def award_points(self):
        if not self.points_awarded and self.recycled_at:
            self.points_earned = self.device_model.points_value
            self.points_awarded = True
            self.save()

class EducationalContent(models.Model):
    CONTENT_TYPES = [
        ('hazard', 'Hazardous Components'),
        ('environment', 'Environmental Impact'),
        ('health', 'Health Effects'),
        ('recycling', 'Recycling Process'),
        ('benefits', 'Benefits of Recycling'),
    ]
    
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    content = models.TextField()
    image = models.ImageField(upload_to='education/', blank=True)
    source = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title