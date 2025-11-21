import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ewaste_manager.settings')
django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User
from django.test import Client

print('Running populate_sample_data...')
try:
    call_command('populate_sample_data')
    print('populate_sample_data: OK')
except Exception as e:
    print('populate_sample_data: ERROR', e)

# Create test user
username = 'testuser'
password = 'pass123'
email = 'test@example.com'
try:
    User.objects.filter(username=username).delete()
    user = User.objects.create_user(username=username, email=email, password=password)
    user.first_name = 'Test'
    user.save()
    print('Created user:', username)
except Exception as e:
    print('User creation error:', e)

# Use test client to login and fetch pages
c = Client()
logged_in = c.login(username=username, password=password)
print('Logged in via test client:', logged_in)

paths = ['/', '/facilities/locator/', '/devices/recycling-info/', '/users/dashboard/']
for p in paths:
    try:
        r = c.get(p)
        content = r.content.decode('utf-8', errors='ignore')
        contains_name = 'Test' in content
        print('\n===', p, 'status', r.status_code, 'contains Test?', contains_name, '===')
        print(content)
    except Exception as e:
        print(p, 'ERROR', e)

print('Done')
