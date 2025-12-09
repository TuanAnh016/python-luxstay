import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

def upgrade_users_table():
    with connection.cursor() as cursor:
        # Check if columns exist to avoid errors
        cursor.execute("DESCRIBE users;")
        columns = [col[0] for col in cursor.fetchall()]
        
        alter_statements = []
        if 'last_login' not in columns:
            alter_statements.append("ADD COLUMN last_login datetime(6) NULL")
        if 'is_superuser' not in columns:
            alter_statements.append("ADD COLUMN is_superuser tinyint(1) NOT NULL DEFAULT 0")
        if 'is_staff' not in columns:
            alter_statements.append("ADD COLUMN is_staff tinyint(1) NOT NULL DEFAULT 0")
        if 'is_active' not in columns:
            alter_statements.append("ADD COLUMN is_active tinyint(1) NOT NULL DEFAULT 1")
        if 'date_joined' not in columns:
            alter_statements.append("ADD COLUMN date_joined datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)")
            
        if alter_statements:
            sql = f"ALTER TABLE users {', '.join(alter_statements)};"
            print(f"Executing: {sql}")
            try:
                cursor.execute(sql)
                print("Table 'users' upgraded successfully.")
            except Exception as e:
                print(f"Error upgrading table: {e}")
        else:
            print("Table 'users' already has all required columns.")

if __name__ == "__main__":
    upgrade_users_table()
