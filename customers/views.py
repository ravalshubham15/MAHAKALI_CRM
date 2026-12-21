from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import Customer, Order
from .forms import CustomerForm, OrderForm


@login_required
def customer_list(request):
    search = request.GET.get('search', '')

    customers = Customer.objects.prefetch_related('orders').all()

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
            messages.success(request, 'Customer added successfully.')
            return redirect('customers:list')
    else:
        form = CustomerForm()

    return render(request, 'customers/add_customer.html', {
        'form': form,
        'title': 'Add New Customer',
    })


@login_required
def edit_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            form.save()
            messages.success(request, 'Customer updated successfully.')
            return redirect('customers:list')
    else:
        form = CustomerForm(instance=customer)

    return render(request, 'customers/add_customer.html', {
        'form': form,
        'title': 'Edit Customer',
    })


@login_required
def delete_customer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    if request.method == 'POST':
        try:
            customer.delete()
            messages.success(request, 'Customer deleted successfully.')

        except ProtectedError:
            messages.error(
                request,
                'This customer cannot be deleted because Orders or Invoices are linked to this customer.'
            )

        return redirect('customers:list')

    return render(request, 'customers/confirm_delete.html', {
        'customer': customer,
    })


@login_required
def order_list(request):
    import re
    from urllib.parse import quote

    search = request.GET.get('search', '').strip()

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
            whatsapp_texts = [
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
                for label, message in whatsapp_texts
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
            messages.success(request, 'Order added successfully.')
            return redirect('customers:orders')
    else:
        form = OrderForm()

    return render(request, 'customers/add_order.html', {
        'form': form,
        'title': 'Add New Order',
    })


@login_required
def edit_order(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)

        if form.is_valid():
            form.save()
            messages.success(request, 'Order updated successfully.')
            return redirect('customers:orders')
    else:
        form = OrderForm(instance=order)

    return render(request, 'customers/add_order.html', {
        'form': form,
        'title': 'Edit Order',
    })


@login_required
def delete_order(request, pk):
    order = get_object_or_404(Order, pk=pk)

    if request.method != 'POST':
        return redirect('customers:orders')

    try:
        order.delete()
        messages.success(request, 'Order deleted successfully.')

    except ProtectedError:
        messages.error(
            request,
            'This order cannot be deleted because it is linked to protected records such as an invoice.'
        )

    return redirect('customers:orders')
