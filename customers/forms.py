
from django import forms
from .models import Customer,Order

class CustomerForm(forms.ModelForm):

    class Meta:
        model = Customer

        fields = [
            'name',
            'mobile',
            'whatsapp',
            'address',
            'gst_number',
            'opening_balance',
            'notes',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter customer name'
            }),
            'mobile': forms.TextInput(attrs={
                'placeholder': 'Enter mobile number'
            }),
            'whatsapp': forms.TextInput(attrs={
                'placeholder': 'Enter WhatsApp number'
            }),
            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Enter full address'
            }),
            'gst_number': forms.TextInput(attrs={
                'placeholder': 'GST number (optional)'
            }),
            'opening_balance': forms.NumberInput(attrs={
                'step': '0.01'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Additional notes'
            }),
        }

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'customer',
            'order_number',
            'material_details',
            'quantity',
            'rate_per_kg',
            'order_date',
            'delivery_date',
            'status',
            'notes',
        ]

        widgets = {
            'order_date': forms.DateInput(attrs={'type': 'date'}),
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
            'material_details': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }