
from django.urls import path
from . import views

app_name = 'stock'

urlpatterns = [
    path('', views.stock_list, name='list'),

    path('add-material/', views.add_material, name='add_material'),

    path('edit-material/<int:pk>/', views.edit_material, name='edit_material'),

    path('delete-material/<int:pk>/', views.delete_material, name='delete_material'),

    path('in/', views.stock_movement, {'movement_type': 'IN'}, name='stock_in'),

    path('out/', views.stock_movement, {'movement_type': 'OUT'}, name='stock_out'),

    path('history/', views.stock_history, name='history'),
]
