
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.payment_list, name='list'),
    path('add/', views.add_payment, name='add'),
    path(
        'outstanding/',
        views.outstanding_report,
        name='outstanding'
    ),
]
