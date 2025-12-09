import os
import django
import sys

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from main.models import Product

def inspect_images():
    # Force UTF-8 for console output to avoid encoding errors on Windows
    sys.stdout.reconfigure(encoding='utf-8')
    
    products = Product.objects.all()[:5]
    print(f"Found {products.count()} products.")
    for p in products:
        print(f"Product: {p.name}, Image Field Value: '{p.image}'")

if __name__ == '__main__':
    inspect_images()
