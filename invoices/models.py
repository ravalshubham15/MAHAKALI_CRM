
from django.db import models
from django.utils import timezone
from decimal import Decimal

from customers.models import Customer, Order
from stock.models import Material


# =====================================
# INVOICE
# =====================================

class Invoice(models.Model):

    TAX_TYPES = [
        ('CGST_SGST', 'CGST + SGST'),
        ('IGST', 'IGST'),
    ]

    PAYMENT_STATUS = [
        ('Unpaid', 'Unpaid'),
        ('Partially Paid', 'Partially Paid'),
        ('Paid', 'Paid'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='invoices',
        null=True,
        blank=True
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name='invoices',
        null=True,
        blank=True
    )

    invoice_number = models.CharField(
        max_length=50,
        unique=True
    )

    invoice_date = models.DateField(default=timezone.now)

    due_date = models.DateField(
        blank=True,
        null=True
    )

    place_of_supply = models.CharField(
        max_length=100,
        default='24-Gujarat'
    )

    shipping_address = models.TextField(blank=True)

    tax_type = models.CharField(
        max_length=20,
        choices=TAX_TYPES,
        default='CGST_SGST'
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='Unpaid'
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_number

    @property
    def total_taxable_amount(self):
        return sum(
            (item.taxable_value for item in self.items.all()),
            Decimal('0')
        )

    @property
    def total_tax_amount(self):
        return sum(
            (item.tax_amount for item in self.items.all()),
            Decimal('0')
        )

    @property
    def total_amount(self):
        return self.total_taxable_amount + self.total_tax_amount

    @property
    def cgst_amount(self):
        if self.tax_type == 'CGST_SGST':
            return self.total_tax_amount / 2
        return Decimal('0')

    @property
    def sgst_amount(self):
        if self.tax_type == 'CGST_SGST':
            return self.total_tax_amount / 2
        return Decimal('0')

    @property
    def igst_amount(self):
        if self.tax_type == 'IGST':
            return self.total_tax_amount
        return Decimal('0')

    class Meta:
        ordering = ['-invoice_date']


# =====================================
# INVOICE ITEM
# =====================================

class InvoiceItem(models.Model):

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items'
    )

    # Material is now managed by separate Stock app
    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        related_name='invoice_items',
        null=True,
        blank=True
    )

    description = models.CharField(max_length=255)

    hsn_sac = models.CharField(
        max_length=30,
        blank=True
    )

    rate = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3
    )

    gst_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=18
    )

    @property
    def taxable_value(self):
        return self.rate * self.quantity

    @property
    def tax_amount(self):
        return self.taxable_value * self.gst_rate / 100

    @property
    def amount(self):
        return self.taxable_value + self.tax_amount

    def __str__(self):
        return self.description
