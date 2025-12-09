import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

def inspect_table():
    with connection.cursor() as cursor:
        try:
            cursor.execute("DESCRIBE users;")
            columns = cursor.fetchall()
            print("Table 'users' schema:")
            for col in columns:
                print(col)
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    inspect_table()
