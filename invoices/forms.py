
from django import forms
from django.forms import inlineformset_factory

from .models import Invoice, InvoiceItem
from stock.models import Material


class MaterialSelect(forms.Select):

    def create_option(
        self, name, value, label, selected,
        index, subindex=None, attrs=None
    ):
        option = super().create_option(
            name, value, label, selected,
            index, subindex, attrs
        )

        material = getattr(value, 'instance', None)

        if material:
            option['attrs']['data-name'] = material.name
            option['attrs']['data-hsn'] = material.hsn_sac
            option['attrs']['data-rate'] = str(material.rate)
            option['attrs']['data-gst'] = str(material.gst_rate)

        return option


class InvoiceForm(forms.ModelForm):

    class Meta:
        model = Invoice

        fields = [
            'customer',
            'invoice_number',
            'invoice_date',
            'due_date',
            'place_of_supply',
            'shipping_address',
            'tax_type',
            'payment_status',
            'notes',
        ]

        widgets = {
            'invoice_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'due_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'invoice_number': forms.TextInput(
                attrs={'placeholder': 'Enter invoice number'}
            ),
            'shipping_address': forms.Textarea(
                attrs={'rows': 2}
            ),
            'notes': forms.Textarea(
                attrs={'rows': 2}
            ),
        }


class InvoiceItemForm(forms.ModelForm):

    material = forms.ModelChoiceField(
        queryset=Material.objects.all().order_by('name'),
        required=False,
        empty_label="Select Material",
        widget=MaterialSelect()
    )

    class Meta:
        model = InvoiceItem

        fields = [
            'material',
            'description',
            'hsn_sac',
            'rate',
            'quantity',
            'gst_rate',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['description'].required = False
        self.fields['rate'].required = False
        self.fields['gst_rate'].required = False

    def clean(self):
        cleaned_data = super().clean()

        material = cleaned_data.get('material')

        if material:
            cleaned_data['description'] = material.name
            cleaned_data['hsn_sac'] = material.hsn_sac
            cleaned_data['rate'] = material.rate
            cleaned_data['gst_rate'] = material.gst_rate

        else:
            if not cleaned_data.get('description'):
                self.add_error(
                    'description',
                    'Enter item description or select material.'
                )

            if cleaned_data.get('rate') is None:
                self.add_error(
                    'rate',
                    'Enter item rate or select material.'
                )

            if cleaned_data.get('gst_rate') is None:
                cleaned_data['gst_rate'] = 18

        return cleaned_data


InvoiceItemFormSet = inlineformset_factory(
    Invoice,
    InvoiceItem,
    form=InvoiceItemForm,
    extra=1,
    min_num=1,
    validate_min=True,
    can_delete=True
)
