import os
import django
import sys

# Force UTF-8 for stdout
sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from main.models import Product

with open('image_list.txt', 'w', encoding='utf-8') as f:
    products = Product.objects.all()
    for p in products:
        f.write(f"{p.image}\n")
        print(f"Image: {p.image}")
