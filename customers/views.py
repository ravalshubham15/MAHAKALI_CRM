
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Customer,Order
from .forms import CustomerForm,OrderForm


@login_required
def customer_list(request):

    search = request.GET.get('search', '')

    customers = Customer.objects.all()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(mobile__icontains=search) |
            Q(whatsapp__icontains=search)
        )

    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'search': search,
    })


@login_required
def add_customer(request):

    if request.method == 'POST':
        form = CustomerForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('customers:list')

    else:
        form = CustomerForm()

    return render(request, 'customers/add_customer.html', {
        'form': form,
        'title': 'Add New Customer',
    })


@login_required
def order_list(request):
    search = request.GET.get('search', '')
    orders = Order.objects.select_related('customer').all()

    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(customer__name__icontains=search)
        )

    return render(request, 'customers/order_list.html', {
        'orders': orders,
        'search': search,
    })


@login_required
def add_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('customers:orders')
    else:
        form = OrderForm()

    return render(request, 'customers/add_order.html', {
        'form': form,
    })
