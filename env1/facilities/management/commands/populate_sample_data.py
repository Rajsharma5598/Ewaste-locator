from django.core.management.base import BaseCommand
from facilities.models import WasteFacility
from devices.models import DeviceCategory, DeviceModel, EducationalContent

class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        # Create India (Punjab - Jalandhar) sample facilities
        facilities = [
            {
                'name': 'Punjab Pollution Control Board E-Waste Hub',
                'facility_type': 'collection',
                'address': 'Plot 240, Industrial Area, Focal Point',
                'city': 'Jalandhar',
                'state': 'Punjab',
                'zip_code': '144004',
                'country': 'India',
                'latitude': 31.3005,
                'longitude': 75.5589,
                'phone': '+91 181 2221870',
                'operating_hours': 'Mon-Sat: 9:30AM-6:00PM',
                'accepted_materials': 'Computers, laptops, servers, networking equipment'
            },
            {
                'name': 'EcoSikh Recycling & Recovery',
                'facility_type': 'recycling',
                'address': 'D-58, Phase V, Leather Complex Road, ALFA Estate',
                'city': 'Jalandhar',
                'state': 'Punjab',
                'zip_code': '144021',
                'country': 'India',
                'latitude': 31.3542,
                'longitude': 75.5501,
                'phone': '+91 181 2601822',
                'operating_hours': 'Mon-Sat: 9:00AM-7:00PM',
                'accepted_materials': 'Televisions, refrigerators, air conditioners, batteries'
            },
            {
                'name': 'Sahibzada Ajit Singh Drop-off Centre',
                'facility_type': 'drop_off',
                'address': 'GT Road, Near Lyallpur Khalsa College',
                'city': 'Jalandhar',
                'state': 'Punjab',
                'zip_code': '144001',
                'country': 'India',
                'latitude': 31.3316,
                'longitude': 75.5762,
                'phone': '+91 98765 11223',
                'operating_hours': 'Daily: 8:00AM-8:00PM',
                'accepted_materials': 'Mobiles, chargers, small gadgets, mixed e-waste'
            },
            {
                'name': 'SmartServe Retail Take-Back',
                'facility_type': 'retail',
                'address': 'City Centre Mall, Ladowali Road',
                'city': 'Jalandhar',
                'state': 'Punjab',
                'zip_code': '144003',
                'country': 'India',
                'latitude': 31.3219,
                'longitude': 75.5774,
                'phone': '+91 181 5027788',
                'operating_hours': 'Mon-Sun: 10:00AM-10:00PM',
                'accepted_materials': 'Smartphones, tablets, accessories, wearables'
            }
        ]

        for facility_data in facilities:
            WasteFacility.objects.get_or_create(
                name=facility_data['name'],
                defaults=facility_data
            )

        # Create device categories
        categories = [
            {'name': 'Smartphones', 'description': 'Mobile phones and smartphones'},
            {'name': 'Laptops', 'description': 'Laptop computers and notebooks'},
            {'name': 'Tablets', 'description': 'Tablets and e-readers'},
        ]

        for category_data in categories:
            DeviceCategory.objects.get_or_create(
                name=category_data['name'],
                defaults=category_data
            )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated sample data')
        )