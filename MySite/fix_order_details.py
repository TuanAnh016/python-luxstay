"""Script to remove unique constraint from order_detailscol"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    try:
        # Try to drop the unique index
        cursor.execute("ALTER TABLE order_details DROP INDEX order_detailscol_UNIQUE")
        print("Successfully dropped unique constraint!")
    except Exception as e:
        print(f"Error dropping index: {e}")
        try:
            # Alternative: try to find and drop any unique constraint
            cursor.execute("SHOW INDEX FROM order_details WHERE Column_name = 'order_detailscol'")
            indexes = cursor.fetchall()
            print(f"Found indexes: {indexes}")
            for idx in indexes:
                if idx[1] == 0:  # Non_unique = 0 means it's unique
                    index_name = idx[2]  # Key_name
                    print(f"Dropping index: {index_name}")
                    cursor.execute(f"ALTER TABLE order_details DROP INDEX {index_name}")
                    print(f"Dropped {index_name}!")
        except Exception as e2:
            print(f"Alternative also failed: {e2}")

print("Done!")
