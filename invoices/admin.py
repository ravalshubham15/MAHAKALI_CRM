
from django.contrib import admin
from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):

    list_display = (
        'invoice_number',
        'order',
        'invoice_date',
        'due_date',
        'payment_status',
    )

    list_filter = (
        'payment_status',
        'invoice_date',
    )

    search_fields = (
        'invoice_number',
        'order__order_number',
        'order__customer__name',
    )

    inlines = [InvoiceItemInline]
