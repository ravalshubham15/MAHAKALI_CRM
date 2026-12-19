
from django.db import models
from django.utils import timezone


class Expense(models.Model):

    CATEGORY_CHOICES = [
        ('Electricity', 'Electricity'),
        ('Machine Maintenance', 'Machine Maintenance'),
        ('Salary', 'Salary'),
        ('Transport', 'Transport'),
        ('Rent', 'Rent'),
        ('Office', 'Office'),
        ('Other', 'Other'),
    ]

    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('UPI', 'UPI'),
        ('Bank Transfer', 'Bank Transfer'),
    ]

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    expense_date = models.DateField(default=timezone.now)

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default='Cash'
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.category} - ₹{self.amount}"

    class Meta:
        ordering = ['-expense_date']
