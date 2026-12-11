from django import forms
from .models import Order


class OrderCreateForm(forms.ModelForm):

  class Meta:
    model = Order
    fields = ['full_name', 'phone', 'address', 'payment_method']
    widgets = {
        'full_name': forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Ваше ПІБ'}
        ),
        'phone': forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '+380XXXXXXXXX'}
        ),
        'address': forms.Textarea(
            attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Адреса доставки',
            }
        ),
        'payment_method': forms.Select(attrs={'class': 'form-control'}),
    }

  def clean_phone(self):
    phone = self.cleaned_data['phone'].strip()
    allowed_chars = set('+0123456789 ')

    if any(char not in allowed_chars for char in phone):
      raise forms.ValidationError(
          'Телефон може містити тільки цифри, пробіли та знак +.'
      )

    if len(phone) < 10:
      raise forms.ValidationError('Телефон занадто короткий.')

    return phone