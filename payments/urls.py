
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.payment_list, name='list'),
    path('add/', views.add_payment, name='add'),

    path('<int:pk>/edit/', views.edit_payment, name='edit'),
    path('<int:pk>/delete/', views.delete_payment, name='delete'),

    path(
        'outstanding/',
        views.outstanding_report,
        name='outstanding'
    ),
]
