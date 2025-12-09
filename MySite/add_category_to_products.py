# Script to add category_id to products table and update products (MySQL version)
import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')

import django
django.setup()

from django.db import connection

# Step 1: Add category_id column to products table if not exists
with connection.cursor() as cursor:
    # Check if column exists using MySQL syntax
    cursor.execute("SHOW COLUMNS FROM products LIKE 'category_id'")
    column_exists = cursor.fetchone()
    
    if not column_exists:
        print("Adding category_id column...")
        cursor.execute("ALTER TABLE products ADD COLUMN category_id INT NULL, ADD FOREIGN KEY (category_id) REFERENCES categories(id)")
        print("Column added successfully!")
    else:
        print("category_id column already exists")

# Step 2: Get categories
from main.models import Category, Product
categories = list(Category.objects.all())
print("\nCategories found:", len(categories))
for c in categories:
    print(f"  ID: {c.id}")

# Step 3: Get products and assign categories
products = list(Product.objects.all())
print(f"\nTotal products: {len(products)}")

# Assign category based on product position (round-robin)
if categories:
    with connection.cursor() as cursor:
        for i, product in enumerate(products):
            cat_id = categories[i % len(categories)].id
            cursor.execute("UPDATE products SET category_id = %s WHERE id = %s", [cat_id, product.id])
            print(f"  Product ID {product.id} -> Category ID {cat_id}")
    print("\nProducts updated with category_id!")

print("\nDone!")
