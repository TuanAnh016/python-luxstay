from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),
    path('about/', views.about_page, name='about'),
    path('category/', views.category_page, name='category'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('search/', views.search_page, name='search'),
    path('product/<int:id>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_page, name='cart'),
    path('add_cart/<int:product_id>/', views.add_to_cart, name='add_cart'),
    path('remove_cart/<int:product_id>/', views.remove_cart, name='remove_cart'),
    path('remove_cart_item/<int:product_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('checkout/', views.checkout_page, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('register/', views.register_page, name='register'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
    
    # AJAX Cart API Endpoints
    path('api/cart/update/<int:product_id>/', views.update_cart_ajax, name='update_cart_ajax'),
    path('api/cart/add/<int:product_id>/', views.add_cart_ajax, name='add_cart_ajax'),
    path('api/cart/remove/<int:product_id>/', views.remove_cart_ajax, name='remove_cart_ajax'),
    path('api/cart/delete/<int:product_id>/', views.remove_cart_item_ajax, name='remove_cart_item_ajax'),
]
