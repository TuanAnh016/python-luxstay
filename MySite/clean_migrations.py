import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

def clean_migrations():
    with connection.cursor() as cursor:
        try:
            cursor.execute("DELETE FROM django_migrations WHERE app='main' AND name='0005_user';")
            print("Deleted '0005_user' from django_migrations.")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    clean_migrations()
