from collections import Counter
from math import radians, sin, cos, sqrt, atan2

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import WasteFacility, FacilityReview
from devices.models import EducationalContent

def home(request):
    facilities = WasteFacility.objects.filter(is_active=True)[:5]
    educational_content = EducationalContent.objects.filter(is_active=True)[:3]
    
    context = {
        'facilities': facilities,
        'educational_content': educational_content,
    }
    return render(request, 'home.html', context)

def facility_locator(request):
    facilities = WasteFacility.objects.filter(
        is_active=True,
        state__iexact='Punjab',
        city__icontains='Jalandhar'
    )

    default_lat, default_lng = 31.3260, 75.5762

    material_tokens = []
    facility_markers = []
    # Add materials_list to each facility for template use
    facilities_list = []
    for facility in facilities:
        materials_list = [
            item.strip() for item in facility.accepted_materials.split(',')
            if item.strip()
        ] if facility.accepted_materials else []
        # Add materials_list as an attribute to the facility object
        facility.materials_list = materials_list
        facilities_list.append(facility)
        material_tokens.extend(materials_list)

        marker = {
            'id': facility.id,
            'name': facility.name,
            'type': facility.get_facility_type_display(),
            'type_key': facility.facility_type,
            'address': facility.address,
            'city': facility.city,
            'state': facility.state,
            'zip_code': facility.zip_code,
            'phone': facility.phone,
            'email': facility.email,
            'website': facility.website,
            'materials': materials_list,
            'hours': facility.operating_hours,
            'lat': float(facility.latitude) if facility.latitude is not None else None,
            'lng': float(facility.longitude) if facility.longitude is not None else None,
        }
        facility_markers.append(marker)

    type_counter = Counter(facilities.values_list('facility_type', flat=True))
    type_labels = dict(WasteFacility.FACILITY_TYPES)
    type_summary = [
        {
            'key': key,
            'label': type_labels.get(key, key.title()),
            'count': type_counter.get(key, 0)
        }
        for key, _ in WasteFacility.FACILITY_TYPES
    ]

    popular_materials = sorted(
        Counter(material_tokens).items(),
        key=lambda item: item[1],
        reverse=True
    )[:6]

    context = {
        'facilities': facilities_list,
        'facility_markers': facility_markers,
        'type_summary': type_summary,
        'popular_materials': [material for material, _ in popular_materials],
        'default_lat': default_lat,
        'default_lng': default_lng,
    }
    return render(request, 'facilities/locator.html', context)

def facility_detail(request, facility_id):
    facility = get_object_or_404(WasteFacility, id=facility_id, is_active=True)
    reviews = facility.reviews.all().order_by('-created_at')[:10]
    
    context = {
        'facility': facility,
        'reviews': reviews,
    }
    return render(request, 'facilities/detail.html', context)

def find_nearest_facilities(request):
    if request.method == 'GET':
        lat = request.GET.get('lat')
        lng = request.GET.get('lng')
        radius = request.GET.get('radius', 10)  # Default 10km radius
        
        if not lat or not lng:
            return JsonResponse({'error': 'Latitude and longitude required'}, status=400)
        
        try:
            user_lat = float(lat)
            user_lng = float(lng)
            radius = float(radius)
            
            # Validate coordinate ranges
            if not (-90 <= user_lat <= 90) or not (-180 <= user_lng <= 180):
                return JsonResponse({'error': 'Invalid coordinate range'}, status=400)
            
            facilities = WasteFacility.objects.filter(is_active=True)
            nearest_facilities = []
            
            for facility in facilities:
                if facility.latitude is not None and facility.longitude is not None:
                    try:
                        facility_lat = float(facility.latitude)
                        facility_lng = float(facility.longitude)
                        distance = calculate_distance(
                            user_lat, user_lng, 
                            facility_lat, facility_lng
                        )
                        
                        if distance <= radius:
                            nearest_facilities.append({
                                'id': facility.id,
                                'name': facility.name,
                                'type': facility.get_facility_type_display(),
                                'address': facility.address,
                                'city': facility.city,
                                'phone': facility.phone or '',
                                'distance': round(distance, 2),
                                'lat': facility_lat,
                                'lng': facility_lng,
                            })
                    except (ValueError, TypeError) as e:
                        # Skip facilities with invalid coordinates
                        continue
            
            # Sort by distance
            nearest_facilities.sort(key=lambda x: x['distance'])
            
            return JsonResponse({'facilities': nearest_facilities})
            
        except ValueError as e:
            return JsonResponse({'error': f'Invalid coordinates: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Server error: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate distance between two points in kilometers using Haversine formula"""
    R = 6371  # Earth's radius in km
    
    lat1_rad = radians(lat1)
    lat2_rad = radians(lat2)
    delta_lat = radians(lat2 - lat1)
    delta_lng = radians(lng2 - lng1)
    
    a = (sin(delta_lat/2) * sin(delta_lat/2) + 
         cos(lat1_rad) * cos(lat2_rad) * 
         sin(delta_lng/2) * sin(delta_lng/2))
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c

def educational_popup(request, content_type):
    content = EducationalContent.objects.filter(
        content_type=content_type, 
        is_active=True
    ).first()
    
    if content:
        return JsonResponse({
            'title': content.title,
            'content': content.content,
            'source': content.source
        })
    else:
        return JsonResponse({'error': 'Content not found'}, status=404)