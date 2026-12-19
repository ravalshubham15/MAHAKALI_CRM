
from django import forms
from .models import Reminder


class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder

        fields = [
            'customer',
            'title',
            'description',
            'reminder_date',
            'priority',
            'status',
        ]

        widgets = {
            'customer': forms.Select(attrs={
                'class': 'form-control',
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter reminder title',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter reminder details',
            }),

            'reminder_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'type': 'datetime-local',
                    'class': 'form-control',
                    'step': '60',
                }
            ),

            'priority': forms.Select(attrs={
                'class': 'form-control',
            }),

            'status': forms.Select(attrs={
                'class': 'form-control',
            }),
        }
