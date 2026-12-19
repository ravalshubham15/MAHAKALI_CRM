
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from customers.models import Customer, Order


@login_required
def home(request):
    context = {
        "total_customers": Customer.objects.count(),
        "total_orders": Order.objects.count(),
        "pending_payments": sum(
            customer.closing_balance
            for customer in Customer.objects.all()
            if customer.closing_balance > 0
        ),
        "total_stock": 0,
        "user": request.user,
    }

    return render(request, "dashboard/home.html", context)
