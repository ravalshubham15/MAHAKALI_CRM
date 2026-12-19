
from django.contrib import admin
from .models import Expense


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):

    list_display = (
        'category',
        'description',
        'amount',
        'expense_date',
        'payment_method',
    )

    list_filter = (
        'category',
        'payment_method',
        'expense_date',
    )

    search_fields = (
        'category',
        'description',
    )
