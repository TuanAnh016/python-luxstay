from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib import messages
from .models import Product, Category

User = get_user_model()

def home_page(request):
    products = Product.objects.all()[:5]
    context = {
        'products': products,
        'title': 'Trang chủ MySite',
        'description': 'Chào mừng đến với website Django của bạn!',
        'total_products': Product.objects.count()
    }
    return render(request, 'main/home.html', context)

def about_page(request):
    context = {
        'title': 'Giới thiệu',
        'description': 'Website được xây dựng bằng Django'
    }
    return render(request, 'main/about.html', context)

def category_page(request):
    categories = Category.objects.all()
    context = {
        'title': 'Danh mục Bất động sản',
        'categories': categories
    }
    return render(request, 'main/category.html', context)

def category_detail(request, category_id):
    from django.shortcuts import get_object_or_404
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    context = {
        'title': category.name,
        'category': category,
        'products': products
    }
    return render(request, 'main/category_detail.html', context)

def search_page(request):
    keyword = request.GET.get('q', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    
    products = Product.objects.all()
    
    if keyword:
        products = products.filter(name__icontains=keyword)
    
    if min_price:
        products = products.filter(price__gte=min_price)
        
    if max_price:
        products = products.filter(price__lte=max_price)
        
    context = {
        'title': 'Tìm kiếm',
        'products': products,
        'keyword': keyword,
        'min_price': min_price,
        'max_price': max_price
    }
    return render(request, 'main/search.html', context)

def product_detail(request, id):
    product = Product.objects.get(id=id)
    return render(request, 'main/product_detail.html', {'product': product, 'title': product.name})

from .models import Product, Cart, CartItem
from django.core.exceptions import ObjectDoesNotExist

# ... existing code ...

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_to_cart(request, product_id):
    current_user = request.user
    product = Product.objects.get(id=product_id) # Using id to be consistent
    
    # If the user is authenticated, we could attach to user, but for now focusing on session based matching simple plan
    # or we can handle both. The plan was "Linked to User (optional) and session_key".
    # check if user is authenticated later if needed.
    
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            cart_id = _cart_id(request)
        )
    cart.save()

    try:
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.quantity += 1
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(
            product = product,
            quantity = 1,
            cart = cart
        )
        cart_item.save()
    
    return redirect('cart')

def remove_cart(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = Product.objects.get(id=product_id)
    cart_item = CartItem.objects.get(product=product, cart=cart)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('cart')

def remove_cart_item(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = Product.objects.get(id=product_id)
    cart_item = CartItem.objects.get(product=product, cart=cart)
    cart_item.delete()
    return redirect('cart')

# AJAX Cart API Endpoints
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

def update_cart_ajax(request, product_id):
    """Update cart item quantity via AJAX"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            new_quantity = int(data.get('quantity', 1))
            
            if new_quantity < 1:
                new_quantity = 1
            
            cart = Cart.objects.get(cart_id=_cart_id(request))
            product = Product.objects.get(id=product_id)
            cart_item = CartItem.objects.get(product=product, cart=cart)
            
            cart_item.quantity = new_quantity
            cart_item.save()
            
            # Calculate totals
            cart_items = CartItem.objects.filter(cart=cart, is_active=True)
            total = sum(item.product.price * item.quantity for item in cart_items)
            tax = 0
            grand_total = total + tax
            
            return JsonResponse({
                'success': True,
                'quantity': cart_item.quantity,
                'sub_total': cart_item.product.price * cart_item.quantity,
                'total': total,
                'tax': tax,
                'grand_total': grand_total,
                'item_count': sum(item.quantity for item in cart_items)
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def add_cart_ajax(request, product_id):
    """Add one to cart item quantity via AJAX"""
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        product = Product.objects.get(id=product_id)
        cart_item = CartItem.objects.get(product=product, cart=cart)
        
        cart_item.quantity += 1
        cart_item.save()
        
        # Calculate totals
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        total = sum(item.product.price * item.quantity for item in cart_items)
        tax = 0
        grand_total = total + tax
        
        return JsonResponse({
            'success': True,
            'quantity': cart_item.quantity,
            'sub_total': cart_item.product.price * cart_item.quantity,
            'total': total,
            'tax': tax,
            'grand_total': grand_total,
            'item_count': sum(item.quantity for item in cart_items)
        })
    except CartItem.DoesNotExist:
        # Create new cart item if doesn't exist
        try:
            cart = Cart.objects.get(cart_id=_cart_id(request))
        except Cart.DoesNotExist:
            cart = Cart.objects.create(cart_id=_cart_id(request))
        
        product = Product.objects.get(id=product_id)
        cart_item = CartItem.objects.create(product=product, quantity=1, cart=cart)
        
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        total = sum(item.product.price * item.quantity for item in cart_items)
        
        return JsonResponse({
            'success': True,
            'quantity': 1,
            'sub_total': product.price,
            'total': total,
            'tax': 0,
            'grand_total': total,
            'item_count': sum(item.quantity for item in cart_items)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def remove_cart_ajax(request, product_id):
    """Remove one from cart item quantity via AJAX"""
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        product = Product.objects.get(id=product_id)
        cart_item = CartItem.objects.get(product=product, cart=cart)
        
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
            deleted = False
        else:
            cart_item.delete()
            deleted = True
        
        # Calculate totals
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        total = sum(item.product.price * item.quantity for item in cart_items)
        tax = 0
        grand_total = total + tax
        
        return JsonResponse({
            'success': True,
            'deleted': deleted,
            'quantity': 0 if deleted else cart_item.quantity,
            'sub_total': 0 if deleted else cart_item.product.price * cart_item.quantity,
            'total': total,
            'tax': tax,
            'grand_total': grand_total,
            'item_count': sum(item.quantity for item in cart_items)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def remove_cart_item_ajax(request, product_id):
    """Remove entire cart item via AJAX"""
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        product = Product.objects.get(id=product_id)
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.delete()
        
        # Calculate totals
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        total = sum(item.product.price * item.quantity for item in cart_items)
        tax = 0
        grand_total = total + tax
        
        return JsonResponse({
            'success': True,
            'total': total,
            'tax': tax,
            'grand_total': grand_total,
            'item_count': sum(item.quantity for item in cart_items)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

def cart_page(request, total=0, quantity=0, cart_items=None):
    try:
        tax = 0
        grand_total = 0
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
        
        # tax = (2 * total)/100 # Example tax
        grand_total = total + tax
    except ObjectDoesNotExist:
        pass # Just empty cart

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax if 'tax' in locals() else 0,
        'grand_total': grand_total if 'grand_total' in locals() else 0,
    }
    return render(request, 'main/cart.html', context)

def checkout_page(request):
    # Get cart items
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
    except Cart.DoesNotExist:
        cart_items = []
    
    if not cart_items:
        messages.warning(request, 'Giỏ hàng của bạn đang trống!')
        return redirect('cart')
    
    # Calculate total
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        # Import here to avoid circular import
        from .models import Order, OrderDetail, GuestOrder
        import uuid
        
        # Get form data
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        payment_method = request.POST.get('payment', 'bank')
        
        # Handle user authentication
        user = None
        if request.user.is_authenticated:
            user = request.user
        else:
            # Check if user wants to register quickly
            quick_register = request.POST.get('quick_register', '')
            password = request.POST.get('password', '')
            
            if quick_register and email and password:
                # Register new user quickly
                if User.objects.filter(email=email).exists():
                    messages.error(request, 'Email này đã được đăng ký. Vui lòng đăng nhập hoặc sử dụng email khác.')
                    return redirect('checkout')
                
                try:
                    user = User.objects.create_user(email=email, password=password)
                    login(request, user)
                    messages.success(request, f'Tài khoản đã được tạo với email: {email}')
                except Exception as e:
                    messages.error(request, f'Lỗi tạo tài khoản: {e}')
                    return redirect('checkout')
            else:
                # Require login or quick registration
                messages.warning(request, 'Vui lòng đăng nhập hoặc đăng ký nhanh để thanh toán!')
                context = {
                    'title': 'Thanh toán',
                    'cart_items': cart_items,
                    'total': total,
                    'show_register_form': True,
                    'form_data': {
                        'first_name': first_name,
                        'last_name': last_name,
                        'email': email,
                        'phone': phone,
                        'address': address,
                    }
                }
                return render(request, 'main/checkout.html', context)
        
        # Create order with unique code
        order_code = f"DH{uuid.uuid4().hex[:8].upper()}"
        order = Order.objects.create(
            code=order_code,
            status='Chờ xử lý',
            user=user
        )
        
        # Save guest/customer info to GuestOrder
        GuestOrder.objects.create(
            order_id=order.id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=address,
            payment_method=payment_method
        )
        
        # Create order details for each cart item
        import time
        for idx, item in enumerate(cart_items):
            # Generate unique value for order_detailscol with timestamp
            detail_col = f"{order_code}-{item.product.id}-{idx}-{int(time.time()*1000)}"
            OrderDetail.objects.create(
                order=order,
                product=item.product,
                quanlity=item.quantity,
                price=item.product.price,
                order_detailscol=detail_col
            )
        
        # Clear the cart
        cart_items.delete()
        
        messages.success(request, f'Đặt hàng thành công! Mã đơn hàng: {order_code}')
        return redirect('my_orders')
    
    context = {
        'title': 'Thanh toán',
        'cart_items': cart_items,
        'total': total,
        'show_register_form': not request.user.is_authenticated
    }
    return render(request, 'main/checkout.html', context)

def register_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        # name = request.POST.get('name') # Ignoring name as it is not in User model
        
        if not email or not password:
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email này đã được đăng ký')
            return redirect('register')
        
        try:
            user = User.objects.create_user(email=email, password=password)
            messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Lỗi đăng ký: {e}')
            return redirect('register')
            
    return render(request, 'main/register.html', {'title': 'Đăng ký'})

def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Email hoặc mật khẩu không đúng')
    
    return render(request, 'main/login.html', {'title': 'Đăng nhập'})

def logout_page(request):
    logout(request)
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('home')

def my_orders(request):
    """Hiển thị danh sách đơn hàng của user đã đăng nhập"""
    from django.contrib.auth.decorators import login_required
    from .models import Order, OrderDetail
    
    if not request.user.is_authenticated:
        messages.warning(request, 'Vui lòng đăng nhập để xem đơn hàng!')
        return redirect('login')
    
    orders = Order.objects.filter(user=request.user).order_by('-id')
    
    # Tính tổng tiền cho mỗi đơn hàng
    orders_with_totals = []
    for order in orders:
        details = OrderDetail.objects.filter(order=order)
        total = sum((d.price or 0) * (d.quanlity or 0) for d in details)
        orders_with_totals.append({
            'order': order,
            'details': details,
            'total': total,
            'item_count': details.count()
        })
    
    context = {
        'title': 'Đơn hàng của tôi',
        'orders_data': orders_with_totals
    }
    return render(request, 'main/my_orders.html', context)
