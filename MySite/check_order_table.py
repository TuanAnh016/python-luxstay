import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from django.db import connection

cursor = connection.cursor()
cursor.execute("SHOW COLUMNS FROM `order`")
for col in cursor.fetchall():
    print(col)
