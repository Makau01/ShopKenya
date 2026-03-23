
from django.contrib import admin
from .models import Category, Product, Order, OrderItem, MpesaTransaction
admin.site.register(Category)
admin.site.register(Product)
class OrderItemInline(admin.TabularInline):
    model = OrderItem; extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id','full_name','phone','total','status','mpesa_receipt','created']
    list_filter = ['status']
    inlines = [OrderItemInline]
@admin.register(MpesaTransaction)
class MpesaTransactionAdmin(admin.ModelAdmin):
    list_display = ['id','phone','amount','is_successful','mpesa_receipt','created']
