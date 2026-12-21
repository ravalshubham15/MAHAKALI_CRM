
from decimal import Decimal
import re
from urllib.parse import quote

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.db.models.deletion import ProtectedError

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
            messages.success(request, 'Payment added successfully.')
            return redirect('payments:list')

    else:
        form = PaymentForm()

    return render(request, 'payments/add_payment.html', {
        'form': form,
    })

@login_required
def edit_payment(request, pk):

    payment = get_object_or_404(Payment, pk=pk)

    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)

        if form.is_valid():
            form.save()
            messages.success(request, 'Payment updated successfully.')

            if request.GET.get('next') == 'outstanding':
                return redirect('payments:outstanding')

            return redirect('payments:list')

    else:
        form = PaymentForm(instance=payment)

    return render(request, 'payments/add_payment.html', {
        'form': form,
        'title': 'Edit Payment',
    })


@login_required
def delete_payment(request, pk):

    payment = get_object_or_404(Payment, pk=pk)

    if request.method == 'POST':

        try:
            payment.delete()

            messages.success(
                request,
                'Payment deleted successfully.'
            )

        except ProtectedError:

            messages.error(
                request,
                'This payment cannot be deleted because other records depend on it.'
            )

        if request.GET.get('next') == 'outstanding':
            return redirect('payments:outstanding')

        return redirect('payments:list')

    return render(request, 'payments/confirm_delete.html', {
        'payment': payment,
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

            phone = customer.whatsapp or customer.mobile or ''
            phone = re.sub(r'\D', '', phone)

            if len(phone) == 10:
                phone = '91' + phone

            elif phone.startswith('0') and len(phone) == 11:
                phone = '91' + phone[1:]

            message = (
                f"Dear {customer.name},\n\n"
                f"This is a friendly reminder regarding your "
                f"outstanding payment of Rs. {balance:,.2f} "
                f"at MAHAKALI GRINDING WORKS.\n\n"
                "Kindly arrange the payment at your earliest convenience.\n\n"
                "Thank you."
            )

            reminder_url = ''

            if phone:
                reminder_url = (
                    f"https://wa.me/{phone}?text={quote(message)}"
                )

            outstanding_customers.append({
                'customer': customer,
                'balance': balance,
                'reminder_url': reminder_url,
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
