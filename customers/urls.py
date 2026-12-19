
from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('', views.customer_list, name='list'),
    path('add/', views.add_customer, name='add'),

    path('orders/', views.order_list, name='orders'),
    path('orders/add/', views.add_order, name='add_order'),
]
