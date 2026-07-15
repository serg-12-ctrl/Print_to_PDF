import os
import datetime
from django.shortcuts import render
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.conf import settings
from django.core.mail import EmailMessage

# Настройка путей для WeasyPrint на Windows
os.environ['WEASYPRINT_DLL_DIRECTORIES'] = r'C:\Program Files\GTK3-Runtime Win64\bin'

from weasyprint import HTML
from .forms import InvoiceForm, InvoiceItemFormSet
from .models import InvoiceModel

def generate_invoice_view(request):
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        formset = InvoiceItemFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            # 1. Сохраняем в базу данных SQLite
            invoice = form.save()
            
            # Связываем динамические строки услуг с этим счетом и сохраняем
            formset.instance = invoice
            formset.save()

            # Проверка наличия логотипа
            logo_path = os.path.join(settings.BASE_DIR, 'invoices', 'static', 'invoices', 'logo.png')
            logo_exists = os.path.exists(logo_path)

            # Формируем контекст для HTML-шаблона PDF
            context = {
                'invoice': invoice,
                'items': invoice.items.all(),
                'date': datetime.date.today().strftime('%d.%m.%Y'),
                'logo_path': logo_path,
                'logo_exists': logo_exists,
            }

            # 2. Рендерим HTML и создаем PDF в оперативной памяти
            html_string = render_to_string('invoices/invoice_template.html', context)
            html = HTML(string=html_string)
            pdf_file = html.write_pdf()

            # 3. Отправка на Email (ОБЕРНУТА В АБСОЛЮТНО БЕЗОПАСНЫЙ БЛОК)
            try:
                subject = f"Счет на оплату №{invoice.invoice_number}"
                body = f"Здравствуйте, {invoice.client_name}!\n\nВо вложении находится ваш счет."
                
                email = EmailMessage(
                    subject=subject,
                    body=body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[invoice.client_email],
                )
                email.attach(f"invoice_{invoice.invoice_number}.pdf", pdf_file, 'application/pdf')
                
                
                print("\n" + "="*40 + "\n[ПРИНУДИТЕЛЬНЫЙ ВЫВОД ПИСЬМА В КОНСОЛЬ]:")
                print(f"Кому: {invoice.client_email}\nТема: {subject}\nТекст:\n{body}\nВложение: invoice_{invoice.invoice_number}.pdf прикреплен успешно\n" + "="*40 + "\n")
                # ---------------------------------------------------------------

                email.send(fail_silently=False)
                print("[SUCCESS]: Письмо успешно отправлено (выведено в консоль)!")
            except Exception as e:
                import traceback
                print("\n[EMAIL ERROR] Детали ошибки:")
                traceback.print_exc()
            # 4. Формируем ответ для браузера (ЭТА СТРОКА СРАБОТАЕТ ВСЕГДА)
            response = HttpResponse(pdf_file, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
            return response
    else:
        form = InvoiceForm()
        formset = InvoiceItemFormSet()

    return render(request, 'invoices/form.html', {'form': form, 'formset': formset})
