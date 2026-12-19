
from django import forms
from .models import Expense


class ExpenseForm(forms.ModelForm):

    class Meta:
        model = Expense

        fields = [
            'category',
            'description',
            'amount',
            'expense_date',
            'payment_method',
            'notes',
        ]

        widgets = {
            'expense_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'amount': forms.NumberInput(
                attrs={'step': '0.01', 'placeholder': 'Enter expense amount'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'Enter expense details'}
            ),
            'notes': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'Optional notes'}
            ),
        }
