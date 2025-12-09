import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from main.models import Product

try:
    print("Attempting to fetch products...")
    products = Product.objects.all()
    print(f"Found {products.count()} products.")
    for p in products[:5]:
        print(f" - {p.name} (Price: {p.price})")
except Exception as e:
    print(f"Error: {e}")
