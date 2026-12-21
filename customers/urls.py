from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('', views.customer_list, name='list'),
    path('add/', views.add_customer, name='add'),

    path('<int:pk>/edit/', views.edit_customer, name='edit'),
    path('<int:pk>/delete/', views.delete_customer, name='delete'),

    path('orders/', views.order_list, name='orders'),
    path('orders/add/', views.add_order, name='add_order'),
    path('orders/<int:pk>/edit/', views.edit_order, name='edit_order'),
    path('orders/<int:pk>/delete/', views.delete_order, name='delete_order'),
]
