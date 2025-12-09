from django.contrib import admin
from django.utils.html import format_html
from .models import Product, User, Order, OrderDetail, Category


class OrderDetailInline(admin.TabularInline):
    model = OrderDetail
    extra = 1
    fields = ['product', 'quanlity', 'price']
    
    def sub_total(self, obj):
        if obj.price and obj.quanlity:
            return f"{obj.price * obj.quanlity:,.0f} VNĐ"
        return "0 VNĐ"
    sub_total.short_description = 'Thành tiền'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'price', 'quantity', 'view']
    list_display_links = ['id', 'name']  # Click to edit
    list_editable = ['price', 'quantity']  # Quick edit in list
    search_fields = ['name', 'description']
    list_per_page = 20


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'code', 'get_user_email', 'status', 'get_total', 'get_items_count']
    list_display_links = ['id', 'code']  # Click to edit
    list_editable = ['status']  # Quick edit status in list
    list_filter = ['status']
    search_fields = ['code', 'user__email']
    inlines = [OrderDetailInline]
    list_per_page = 20
    
    fieldsets = (
        ('Thông tin đơn hàng', {
            'fields': ('code', 'user', 'status')
        }),
    )
    
    def get_user_email(self, obj):
        return obj.user.email if obj.user else 'N/A'
    get_user_email.short_description = 'Khách hàng'
    
    def get_total(self, obj):
        total = sum(
            (item.price or 0) * (item.quanlity or 0) 
            for item in obj.orderdetail_set.all()
        )
        return f"{total:,.0f} VNĐ"
    get_total.short_description = 'Tổng tiền'
    
    def get_items_count(self, obj):
        return obj.orderdetail_set.count()
    get_items_count.short_description = 'Số sản phẩm'
    
    class Meta:
        verbose_name = 'Đơn hàng'
        verbose_name_plural = 'Đơn hàng'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description', 'image']
    list_display_links = ['id', 'name']  # Click to edit
    list_editable = ['description']  # Quick edit in list
    search_fields = ['name', 'description']
    list_per_page = 20


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'role', 'is_active', 'is_staff', 'date_joined']
    list_display_links = ['id', 'email']  # Click to edit
    list_editable = ['role', 'is_active', 'is_staff']  # Quick edit in list
    list_filter = ['is_active', 'is_staff', 'role']
    search_fields = ['email']
    list_per_page = 20