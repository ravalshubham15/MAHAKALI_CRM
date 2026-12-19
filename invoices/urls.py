
from django.urls import path
from . import views

app_name = 'invoices'

urlpatterns = [
    path('', views.invoice_list, name='list'),
    path('add/', views.add_invoice, name='add'),
    path('edit/<int:pk>/', views.edit_invoice, name='edit'),
    path('download/<int:pk>/', views.download_invoice, name='download'),
    path('delete/<int:pk>/', views.delete_invoice, name='delete'),
]
