from django.db import models

class InvoiceModel(models.Model):
    invoice_number = models.IntegerField("Номер счета", unique=True)
    sender_name = models.CharField("Исполнитель", max_length=150)
    client_name = models.CharField("Заказчик", max_length=150)
    client_email = models.EmailField("Email заказчика")
    date_created = models.DateField("Дата создания", auto_now_add=True)

    def __str__(self):
        return f"Счет №{self.invoice_number} для {self.client_name}"

    @property
    def total_amount(self):
        return sum(item.total_price for item in self.items.all())

class InvoiceItemModel(models.Model):
    # related_name='items' связывает услуги со счетом (важно для JS-скрипта)
    invoice = models.ForeignKey(InvoiceModel, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField("Наименование услуги", max_length=200)
    item_quantity = models.IntegerField("Количество", default=1)
    item_price = models.DecimalField("Цена за единицу (руб.)", max_digits=10, decimal_places=2)

    @property
    def total_price(self):
        return self.item_quantity * self.item_price
