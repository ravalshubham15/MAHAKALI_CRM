
from decimal import Decimal

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum

from .models import Payment
from .forms import PaymentForm
from customers.models import Customer


@login_required
def payment_list(request):
    search = request.GET.get('search', '')

    payments = Payment.objects.select_related('customer').all()

    if search:
        payments = payments.filter(
            Q(customer__name__icontains=search) |
            Q(transaction_reference__icontains=search)
        )

    total_received = Payment.objects.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0')

    return render(request, 'payments/payment_list.html', {
        'payments': payments,
        'search': search,
        'total_received': total_received,
    })


@login_required
def add_payment(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('payments:list')

    else:
        form = PaymentForm()

    return render(request, 'payments/add_payment.html', {
        'form': form,
    })


@login_required
def outstanding_report(request):
    search = request.GET.get('search', '').strip()

    customers = Customer.objects.prefetch_related(
        'orders',
        'payments'
    ).all()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(mobile__icontains=search)
        )

    outstanding_customers = []
    total_outstanding = Decimal('0')

    for customer in customers:
        balance = customer.closing_balance

        if balance > 0:
            outstanding_customers.append({
                'customer': customer,
                'balance': balance,
            })

            total_outstanding += balance

    outstanding_customers.sort(
        key=lambda item: item['balance'],
        reverse=True
    )

    return render(request, 'payments/outstanding_report.html', {
        'outstanding_customers': outstanding_customers,
        'total_outstanding': total_outstanding,
        'search': search,
        'customer_count': len(outstanding_customers),
    })
