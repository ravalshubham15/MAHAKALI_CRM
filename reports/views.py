
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum, Count
from django.utils import timezone
from django.http import HttpResponse
from django.template.loader import render_to_string

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from xhtml2pdf import pisa

from customers.models import Customer, Order
from payments.models import Payment
from expenses.models import Expense


def get_report_data():
    today = timezone.localdate()

    # ALL TIME SALES
    total_sales = Order.objects.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    total_orders = Order.objects.count()

    # TODAY'S SALES
    today_sales = Order.objects.filter(
        order_date=today
    ).aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    today_orders = Order.objects.filter(
        order_date=today
    ).count()

    # MONTHLY SALES
    monthly_orders_queryset = Order.objects.filter(
        order_date__year=today.year,
        order_date__month=today.month
    )

    monthly_sales = monthly_orders_queryset.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    monthly_orders = monthly_orders_queryset.count()

    # PAYMENT COLLECTION
    total_collected = Payment.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # EXPENSES
    total_expenses = Expense.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # OUTSTANDING PAYMENTS
    pending_amount = sum(
        (
            customer.closing_balance
            for customer in Customer.objects.all()
            if customer.closing_balance > 0
        ),
        0
    )

    # MONTHLY COLLECTION
    monthly_collection = Payment.objects.filter(
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # MONTHLY EXPENSES
    monthly_expenses = Expense.objects.filter(
        expense_date__year=today.year,
        expense_date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # CUSTOMER REPORT
    customer_reports = []

    for customer in Customer.objects.all():
        sales = customer.orders.aggregate(
            total=Sum('total_amount')
        )['total'] or 0

        paid = customer.payments.aggregate(
            total=Sum('amount')
        )['total'] or 0

        customer_reports.append({
            'name': customer.name,
            'mobile': customer.mobile,
            'sales': sales,
            'paid': paid,
            'balance': customer.closing_balance,
        })

    # EXPENSE CATEGORY REPORT
    expense_categories = Expense.objects.values(
        'category'
    ).annotate(
        total=Sum('amount')
    ).order_by('-total')

    return {
        'today': today,

        'total_sales': total_sales,
        'total_orders': total_orders,

        'today_sales': today_sales,
        'today_orders': today_orders,

        'monthly_sales': monthly_sales,
        'monthly_orders': monthly_orders,

        'total_collected': total_collected,
        'total_expenses': total_expenses,
        'pending_amount': pending_amount,

        'monthly_collection': monthly_collection,
        'monthly_expenses': monthly_expenses,

        'profit': total_collected - total_expenses,

        'customer_reports': customer_reports,
        'expense_categories': expense_categories,
    }


@login_required
def report_dashboard(request):
    context = get_report_data()

    return render(
        request,
        'reports/report_dashboard.html',
        context
    )


@login_required
def export_excel(request):
    data = get_report_data()

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Business Summary'

    sheet.append(['MAHAKALI GRINDING WORKS'])
    sheet.append(['Business Reports'])
    sheet.append(['Generated Date', str(data['today'])])
    sheet.append([])
    sheet.append(['Report', 'Amount (INR)'])

    summary_rows = [
        ['Total Sales', data['total_sales']],
        ['Total Orders', data['total_orders']],
        ["Today's Sales", data['today_sales']],
        ["Today's Orders", data['today_orders']],
        ['Monthly Sales', data['monthly_sales']],
        ['Monthly Orders', data['monthly_orders']],
        ['Total Payment Collection', data['total_collected']],
        ['Pending Payments', data['pending_amount']],
        ['Total Expenses', data['total_expenses']],
        ['Monthly Collection', data['monthly_collection']],
        ['Monthly Expenses', data['monthly_expenses']],
        ['Collection - Expenses', data['profit']],
    ]

    for row in summary_rows:
        sheet.append(row)

    customer_sheet = workbook.create_sheet('Customer Report')

    customer_sheet.append([
        'Customer Name',
        'Mobile',
        'Total Sales',
        'Paid',
        'Balance'
    ])

    for customer in data['customer_reports']:
        customer_sheet.append([
            customer['name'],
            customer['mobile'],
            float(customer['sales']),
            float(customer['paid']),
            float(customer['balance']),
        ])

    expense_sheet = workbook.create_sheet('Expense Report')

    expense_sheet.append([
        'Category',
        'Total Amount'
    ])

    for item in data['expense_categories']:
        expense_sheet.append([
            item['category'],
            float(item['total']),
        ])

    for ws in workbook.worksheets:
        ws.freeze_panes = 'A2'

        for cell in ws[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill(
                start_color='B8860B',
                end_color='B8860B',
                fill_type='solid'
            )
            cell.alignment = Alignment(horizontal='center')

        for column in ws.columns:
            max_length = max(
                (
                    len(str(cell.value))
                    for cell in column
                    if cell.value is not None
                ),
                default=10
            )

            column_letter = get_column_letter(
                column[0].column
            )

            ws.column_dimensions[column_letter].width = min(
                max_length + 4,
                35
            )

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="Mahakali_Business_Report.xlsx"'
    )

    workbook.save(response)

    return response


@login_required
def export_pdf(request):
    context = get_report_data()

    html = render_to_string(
        'reports/report_pdf.html',
        context
    )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="Mahakali_Business_Report.pdf"'
    )

    result = pisa.CreatePDF(
        html,
        dest=response,
        encoding='utf-8'
    )

    if result.err:
        return HttpResponse(
            'PDF generation failed. Please try again.',
            status=500
        )

    return response
