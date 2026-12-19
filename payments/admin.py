
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'customer',
        'amount',
        'payment_date',
        'payment_method',
        'transaction_reference',
    )

    list_filter = ('payment_method', 'payment_date')

    search_fields = (
        'customer__name',
        'transaction_reference',
    )
