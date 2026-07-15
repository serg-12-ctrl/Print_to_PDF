from django.urls import path
from .views import generate_invoice_view

urlpatterns = [
    path('', generate_invoice_view, name='generate_invoice'),
]
