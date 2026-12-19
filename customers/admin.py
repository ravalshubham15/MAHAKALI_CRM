
from django.contrib import admin
from .models import Customer, Order


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'mobile', 'gst_number', 'opening_balance')
    search_fields = ('name', 'mobile', 'whatsapp')
    list_filter = ('created_at',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'customer',
        'quantity',
        'rate_per_kg',
        'total_amount',
        'status',
        'order_date',
    )
    search_fields = ('order_number', 'customer__name')
    list_filter = ('status', 'order_date')
