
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
    import re
    from urllib.parse import quote

    search = request.GET.get('search', '')
    orders = Order.objects.select_related('customer').all()

    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(customer__name__icontains=search)
        )

    for order in orders:
        customer = order.customer
        phone = customer.whatsapp or customer.mobile or ''

        phone = re.sub(r'\D', '', phone)

        if len(phone) == 10:
            phone = '91' + phone
        elif phone.startswith('0') and len(phone) == 11:
            phone = '91' + phone[1:]

        order.whatsapp_messages = []

        if phone:
            messages = [
                (
                    'Order Confirmation',
                    f"Dear {customer.name},\n\n"
                    f"Your order {order.order_number} has been confirmed.\n"
                    f"Material: {order.material_details}\n"
                    f"Quantity: {order.quantity} KG\n"
                    f"Total Amount: Rs. {order.total_amount}\n\n"
                    "Thank you for choosing MAHAKALI GRINDING WORKS."
                ),
                (
                    'Order In Progress',
                    f"Dear {customer.name},\n\n"
                    f"Your order {order.order_number} is currently in progress.\n"
                    f"Material: {order.material_details}\n\n"
                    "Thank you,\nMAHAKALI GRINDING WORKS"
                ),
                (
                    'Order Completed',
                    f"Dear {customer.name},\n\n"
                    f"Your order {order.order_number} has been completed.\n"
                    f"Material: {order.material_details}\n"
                    f"Quantity: {order.quantity} KG\n\n"
                    "Thank you,\nMAHAKALI GRINDING WORKS"
                ),
                (
                    'Order Delivered',
                    f"Dear {customer.name},\n\n"
                    f"Your order {order.order_number} has been delivered.\n"
                    "Thank you for your business.\n\n"
                    "MAHAKALI GRINDING WORKS"
                ),
            ]

            order.whatsapp_messages = [
                {
                    'label': label,
                    'url': f"https://wa.me/{phone}?text={quote(message)}"
                }
                for label, message in messages
            ]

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
