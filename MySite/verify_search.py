import os
import django
from django.test import RequestFactory
from django.urls import reverse

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'MySite.settings')
django.setup()

from main.views import search_page
from main.models import Product

def test_search():
    factory = RequestFactory()
    
    # Test 1: Search by name (keyword)
    print("Testing search by keyword 'Vinhomes'...")
    # Create a dummy product if not exists for testing (optional, relying on existing data first)
    # Assuming 'Vinhomes' might be in the database from previous steps or we search for something generic
    
    # Let's search for "a" to likely get results if any product exists
    request = factory.get(reverse('search'), {'q': 'a'})
    response = search_page(request)
    
    if response.status_code == 200:
        print("Search page loaded successfully.")
        content = response.content.decode('utf-8')
        if 'Kết quả tìm kiếm' in content:
            print("Search results section found.")
        else:
            print("Search results section MISSING.")
    else:
        print(f"Failed to load search page. Status code: {response.status_code}")

    # Test 2: Search with price filter
    print("\nTesting search with price filter (min_price=0)...")
    request = factory.get(reverse('search'), {'min_price': '0'})
    response = search_page(request)
    if response.status_code == 200:
         content = response.content.decode('utf-8')
         # Check if any product card is rendered (looking for class 'bg-white rounded-xl shadow-lg')
         if 'bg-white rounded-xl shadow-lg' in content:
             print("Product cards found in response.")
         else:
             print("No product cards found (could be valid if db empty, but UI structure check).")

if __name__ == '__main__':
    test_search()
