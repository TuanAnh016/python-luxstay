import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

def fix_password_column():
    with connection.cursor() as cursor:
        try:
            # Increase password length to 128 (standard Django)
            sql = "ALTER TABLE users MODIFY COLUMN password varchar(128) NOT NULL;"
            print(f"Executing: {sql}")
            cursor.execute(sql)
            print("Column 'password' modified successfully.")
        except Exception as e:
            print(f"Error modifying column: {e}")

if __name__ == "__main__":
    fix_password_column()
