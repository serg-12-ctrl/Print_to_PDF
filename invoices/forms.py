from django import forms
from django.forms import inlineformset_factory
from .models import InvoiceModel, InvoiceItemModel

class InvoiceForm(forms.ModelForm):
    class Meta:
        model = InvoiceModel
        fields = ['invoice_number', 'sender_name', 'client_name', 'client_email']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Сохраняем ваши точные лейблы и начальные значения
        self.fields['invoice_number'].label = "Номер счета"
        self.fields['invoice_number'].initial = 101
        self.fields['sender_name'].label = "Исполнитель (Компания/ФИО)"
        self.fields['client_name'].label = "Заказчик (Компания/ФИО)"
        self.fields['client_email'].label = "Email заказчика"

# Создаем формсет для динамических строк
InvoiceItemFormSet = inlineformset_factory(
    InvoiceModel, 
    InvoiceItemModel,
    fields=['item_name', 'item_quantity', 'item_price'],
    extra=1, # Количество пустых строк при загрузке страницы
    can_delete=False,
    widgets={
        'item_name': forms.TextInput(attrs={'placeholder': 'Наименование услуги'}),
        'item_quantity': forms.NumberInput(attrs={'min': '1', 'value': '1'}),
        'item_price': forms.NumberInput(attrs={'step': '0.01', 'placeholder': 'Цена за единицу (руб.)'}),
    }
)
