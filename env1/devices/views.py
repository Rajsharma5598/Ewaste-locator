from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Avg

from .models import DeviceCategory, DeviceModel, UserDevice, EducationalContent
from facilities.models import WasteFacility

def device_recycling_info(request):
    categories = DeviceCategory.objects.all()
    active_devices = DeviceModel.objects.filter(is_active=True).select_related('category')
    devices = active_devices
    
    # Search functionality
    query = request.GET.get('q', '')
    if query:
        devices = devices.filter(
            Q(brand__icontains=query) |
            Q(model_name__icontains=query) |
            Q(model_number__icontains=query)
        )
    
    category_id = request.GET.get('category')
    if category_id:
        devices = devices.filter(category_id=category_id)
    
    category_breakdown = active_devices.values(
        'category__name',
        'category__icon'
    ).annotate(total=Count('id')).order_by('-total')
    
    stats = active_devices.aggregate(
        average_points=Avg('points_value')
    )
    insights = {
        'total_models': active_devices.count(),
        'avg_points': int(stats['average_points'] or 0),
        'heavy_weight': active_devices.order_by('-average_weight_kg').first(),
        'top_points': active_devices.order_by('-points_value').first(),
    }
    
    facility_queryset = WasteFacility.objects.filter(
        is_active=True,
        state__iexact='Punjab',
        city__icontains='Jalandhar'
    ).order_by('name')
    
    facility_recommendations = [
        {
            'id': facility.id,
            'name': facility.name,
            'type': facility.get_facility_type_display(),
            'type_key': facility.facility_type,
            'address': facility.address,
            'city': facility.city,
            'phone': facility.phone,
            'hours': facility.operating_hours,
            'materials': facility.accepted_materials,
            'lat': float(facility.latitude) if facility.latitude else None,
            'lng': float(facility.longitude) if facility.longitude else None,
        }
        for facility in facility_queryset[:5]
    ]
    
    category_facility_map = {
        'Smartphones': 'retail',
        'Laptops': 'recycling',
        'Tablets': 'collection',
        'Televisions': 'recycling',
        'Batteries': 'drop_off',
    }
    
    high_value_devices = active_devices.order_by('-points_value')[:3]
    
    context = {
        'categories': categories,
        'devices': devices,
        'query': query,
        'selected_category': category_id,
        'category_breakdown': category_breakdown,
        'insights': insights,
        'high_value_devices': high_value_devices,
        'facility_recommendations': facility_recommendations,
        'category_facility_map': category_facility_map,
    }
    return render(request, 'devices/recycling_info.html', context)

def device_detail(request, device_id):
    device = get_object_or_404(DeviceModel, id=device_id, is_active=True)
    
    # Get educational content related to this device type
    hazardous_content = EducationalContent.objects.filter(
        content_type='hazard',
        is_active=True
    ).first()
    
    context = {
        'device': device,
        'hazardous_content': hazardous_content,
    }
    return render(request, 'devices/detail.html', context)

@login_required
def add_user_device(request):
    if request.method == 'POST':
        device_model_id = request.POST.get('device_model')
        condition = request.POST.get('condition')
        serial_number = request.POST.get('serial_number', '')
        purchase_year = request.POST.get('purchase_year')
        
        device_model = get_object_or_404(DeviceModel, id=device_model_id)
        
        user_device = UserDevice.objects.create(
            user=request.user,
            device_model=device_model,
            condition=condition,
            serial_number=serial_number,
            purchase_year=purchase_year
        )
        
        return JsonResponse({
            'success': True,
            'device_id': user_device.id,
            'device_name': str(user_device.device_model),
            'points_value': user_device.device_model.points_value
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def mark_device_recycled(request, device_id):
    if request.method == 'POST':
        user_device = get_object_or_404(UserDevice, id=device_id, user=request.user)
        facility_id = request.POST.get('facility_id')
        
        from facilities.models import WasteFacility
        facility = None
        if facility_id:
            facility = get_object_or_404(WasteFacility, id=facility_id)
        
        user_device.recycling_facility = facility
        user_device.save()
        user_device.award_points()
        
        # Update user stats
        request.user.userprofile.update_stats()
        
        return JsonResponse({
            'success': True,
            'points_earned': user_device.points_earned
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
def user_dashboard(request):
    user_devices = UserDevice.objects.filter(user=request.user).order_by('-created_at')
    recycled_devices = user_devices.filter(recycled_at__isnull=False)
    pending_devices = user_devices.filter(recycled_at__isnull=True)
    
    profile = request.user.userprofile
    
    context = {
        'user_devices': user_devices,
        'recycled_devices': recycled_devices,
        'pending_devices': pending_devices,
        'profile': profile,
    }
    return render(request, 'users/dashboard.html', context)

def calculate_points(request):
    if request.method == 'POST':
        device_model_id = request.POST.get('device_model')
        device_model = get_object_or_404(DeviceModel, id=device_model_id)
        
        return JsonResponse({
            'points': device_model.points_value,
            'gold_content': float(device_model.gold_content),
            'silver_content': float(device_model.silver_content),
            'copper_content': float(device_model.copper_content),
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)