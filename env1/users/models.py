from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    
    # Environmental stats
    total_points = models.IntegerField(default=0)
    devices_recycled = models.IntegerField(default=0)
    co2_saved_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Preferences
    email_notifications = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Profile - {self.user.username}"
    
    def update_stats(self):
        from devices.models import UserDevice
        recycled_devices = UserDevice.objects.filter(user=self.user, recycled_at__isnull=False)
        
        self.devices_recycled = recycled_devices.count()
        self.total_points = sum(device.points_earned for device in recycled_devices)
        
        # Calculate CO2 saved (approximate calculation)
        total_weight = sum(float(device.device_model.average_weight_kg) for device in recycled_devices)
        self.co2_saved_kg = total_weight * 2.5  # Approximate CO2 saving per kg of e-waste
        
        self.save()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()