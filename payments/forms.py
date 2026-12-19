
from django import forms
from .models import Payment


class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment

        fields = [
            'customer',
            'amount',
            'payment_date',
            'payment_method',
            'transaction_reference',
            'notes',
        ]

        widgets = {
            'payment_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'amount': forms.NumberInput(
                attrs={'step': '0.01', 'placeholder': 'Enter payment amount'}
            ),
            'transaction_reference': forms.TextInput(
                attrs={'placeholder': 'Transaction ID (optional)'}
            ),
            'notes': forms.Textarea(
                attrs={'rows': 3, 'placeholder': 'Payment notes (optional)'}
            ),
        }
