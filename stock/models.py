
from decimal import Decimal

from django.db import models
from django.utils import timezone


class Material(models.Model):

    UNIT_CHOICES = [
        ('KG', 'Kilogram (KG)'),
        ('PCS', 'Pieces (PCS)'),
        ('NOS', 'Numbers (NOS)'),
        ('MTR', 'Meter (MTR)'),
        ('LTR', 'Liter (LTR)'),
        ('OTHER', 'Other'),
    ]

    name = models.CharField(max_length=200, unique=True)
    hsn_sac = models.CharField(max_length=50, blank=True)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='KG')
    rate = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=18)
    opening_stock = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    minimum_stock = models.DecimalField(max_digits=12, decimal_places=3, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def current_stock(self):
        stock_in = self.stock_movements.filter(
            movement_type='IN'
        ).aggregate(total=models.Sum('quantity'))['total'] or Decimal('0')

        stock_out = self.stock_movements.filter(
            movement_type='OUT'
        ).aggregate(total=models.Sum('quantity'))['total'] or Decimal('0')

        return self.opening_stock + stock_in - stock_out

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class StockMovement(models.Model):

    MOVEMENT_CHOICES = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
    ]

    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        related_name='stock_movements'
    )

    movement_type = models.CharField(
        max_length=3,
        choices=MOVEMENT_CHOICES
    )

    quantity = models.DecimalField(max_digits=12, decimal_places=3)

    movement_date = models.DateField(default=timezone.localdate)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.material.name} - {self.get_movement_type_display()} - {self.quantity}"

    class Meta:
        ordering = ['-movement_date', '-id']
