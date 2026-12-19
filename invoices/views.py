import re
from urllib.parse import quote
import os
from io import BytesIO
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse
from django.conf import settings
from django.contrib.staticfiles import finders

from xhtml2pdf import pisa

from .models import Invoice
from .forms import InvoiceForm, InvoiceItemFormSet


ONES = [
    '', 'One', 'Two', 'Three', 'Four', 'Five',
    'Six', 'Seven', 'Eight', 'Nine', 'Ten',
    'Eleven', 'Twelve', 'Thirteen', 'Fourteen',
    'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen',
    'Nineteen'
]

TENS = [
    '', '', 'Twenty', 'Thirty', 'Forty',
    'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety'
]


def number_to_words(number):

    number = int(number)

    if number == 0:
        return 'Zero'

    if number < 20:
        return ONES[number]

    if number < 100:
        return TENS[number // 10] + (
            ' ' + ONES[number % 10] if number % 10 else ''
        )

    if number < 1000:
        return ONES[number // 100] + ' Hundred' + (
            ' ' + number_to_words(number % 100)
            if number % 100 else ''
        )

    for value, name in [
        (10000000, 'Crore'),
        (100000, 'Lakh'),
        (1000, 'Thousand')
    ]:
        if number >= value:
            return (
                number_to_words(number // value)
                + ' ' + name
                + (
                    ' ' + number_to_words(number % value)
                    if number % value else ''
                )
            )

    return ''


def amount_in_words(amount):

    amount = Decimal(amount).quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )

    rupees = int(amount)
    paise = int((amount - Decimal(rupees)) * 100)

    result = 'INR ' + number_to_words(rupees)

    if paise:
        result += ' and ' + number_to_words(paise) + ' Paise'

    return result + ' Only'


def get_hsn_summary(invoice):

    summary = defaultdict(
        lambda: {
            'hsn_sac': '',
            'gst_rate': Decimal('0.00'),
            'half_gst_rate': Decimal('0.00'),
            'taxable_value': Decimal('0.00'),
            'tax_amount': Decimal('0.00'),
            'central_tax_amount': Decimal('0.00'),
            'state_tax_amount': Decimal('0.00'),
            'total': Decimal('0.00'),
        }
    )

    for item in invoice.items.all():

        key = (item.hsn_sac or 'N/A', item.gst_rate)

        summary[key]['hsn_sac'] = item.hsn_sac or 'N/A'
        summary[key]['gst_rate'] = item.gst_rate
        summary[key]['taxable_value'] += item.taxable_value
        summary[key]['tax_amount'] += item.tax_amount
        summary[key]['total'] += item.amount

        if invoice.tax_type == 'CGST_SGST':

            summary[key]['half_gst_rate'] = (
                item.gst_rate / Decimal('2')
            )

            summary[key]['central_tax_amount'] += (
                item.tax_amount / Decimal('2')
            )

            summary[key]['state_tax_amount'] += (
                item.tax_amount / Decimal('2')
            )

    return list(summary.values())


def pdf_link_callback(uri, rel):

    static_url = settings.STATIC_URL

    if static_url and uri.startswith(static_url):

        relative_path = uri[len(static_url):]

        absolute_path = finders.find(relative_path)

        if absolute_path and os.path.isfile(absolute_path):
            return absolute_path

    return uri


# =====================================
# INVOICE VIEWS
# =====================================


@login_required
def invoice_list(request):

    invoices = Invoice.objects.select_related(
        'customer',
        'order',
        'order__customer'
    ).prefetch_related('items').all()

    for invoice in invoices:

        customer = invoice.customer

        if customer is None and invoice.order:
            customer = invoice.order.customer

        invoice.whatsapp_url = None

        if customer:
            phone = customer.whatsapp or customer.mobile or ''

            # Keep digits only
            phone = re.sub(r'\D', '', phone)

            # Add India country code for 10-digit numbers
            if len(phone) == 10:
                phone = '91' + phone

            elif phone.startswith('0') and len(phone) == 11:
                phone = '91' + phone[1:]

            if phone:

                message = (
                    f"Dear {customer.name},\n\n"
                    f"Please find your invoice details below:\n\n"
                    f"Invoice Number: {invoice.invoice_number}\n"
                    f"Invoice Date: {invoice.invoice_date.strftime('%d-%m-%Y')}\n"
                    f"Total Amount: Rs. {invoice.total_amount:.2f}\n"
                    f"Payment Status: {invoice.payment_status}\n"
                )

                if invoice.due_date:
                    message += (
                        f"Due Date: "
                        f"{invoice.due_date.strftime('%d-%m-%Y')}\n"
                    )

                message += (
                    "\nThank you for your business.\n"
                    "MAHAKALI GRINDING WORKS"
                )

                invoice.whatsapp_url = (
                    f"https://wa.me/{phone}?text={quote(message)}"
                )

    return render(request, 'invoices/invoice_list.html', {
        'invoices': invoices,
    })


@login_required
def add_invoice(request):

    if request.method == 'POST':

        form = InvoiceForm(request.POST)

        invoice = form.save(commit=False) if form.is_valid() else None

        formset = InvoiceItemFormSet(
            request.POST,
            instance=invoice
        )

        if form.is_valid() and formset.is_valid():

            with transaction.atomic():
                invoice.save()
                formset.instance = invoice
                formset.save()

            return redirect('invoices:list')

    else:
        form = InvoiceForm()
        formset = InvoiceItemFormSet()

    return render(request, 'invoices/add_invoice.html', {
        'form': form,
        'formset': formset,
    })


@login_required
def download_invoice(request, pk):

    invoice = get_object_or_404(
        Invoice.objects.select_related(
            'customer',
            'order',
            'order__customer'
        ).prefetch_related('items'),
        pk=pk
    )

    customer = invoice.customer

    if customer is None and invoice.order:
        customer = invoice.order.customer

    if customer is None:
        return HttpResponse(
            'Customer details are missing for this invoice.',
            status=400
        )

    items = list(invoice.items.all())

    total_quantity = sum(
        (item.quantity for item in items),
        Decimal('0')
    )

    context = {
        'invoice': invoice,
        'customer': customer,
        'amount_words': amount_in_words(invoice.total_amount),
        'hsn_summary': get_hsn_summary(invoice),
        'total_quantity': total_quantity,
    }

    html = render(
        request,
        'invoices/invoice_pdf.html',
        context
    ).content.decode('utf-8')

    result = BytesIO()

    pdf = pisa.CreatePDF(
        html,
        dest=result,
        encoding='utf-8',
        link_callback=pdf_link_callback
    )

    if pdf.err:
        return HttpResponse(
            'PDF generation failed. Please check the invoice template and logo path.',
            status=500
        )

    response = HttpResponse(
        result.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="{invoice.invoice_number}.pdf"'
    )

    return response


@login_required
def edit_invoice(request, pk):

    invoice = get_object_or_404(Invoice, pk=pk)

    if request.method == 'POST':

        form = InvoiceForm(request.POST, instance=invoice)

        formset = InvoiceItemFormSet(
            request.POST,
            instance=invoice
        )

        if form.is_valid() and formset.is_valid():

            with transaction.atomic():
                form.save()
                formset.save()

            return redirect('invoices:list')

    else:
        form = InvoiceForm(instance=invoice)

        formset = InvoiceItemFormSet(
            instance=invoice
        )

    return render(request, 'invoices/add_invoice.html', {
        'form': form,
        'formset': formset,
        'edit_mode': True,
    })


@login_required
def delete_invoice(request, pk):

    if request.method == 'POST':
        invoice = get_object_or_404(Invoice, pk=pk)
        invoice.delete()

    return redirect('invoices:list')
