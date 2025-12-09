import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

# Force utf-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')

from main.models import Product

print("Checking Product images:")
try:
    for p in Product.objects.all():
        print(f"ID: {p.id}, Image: '{p.image}'")
except Exception as e:
    print(f"Error: {e}")
