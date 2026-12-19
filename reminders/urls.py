
from django.urls import path
from . import views

app_name = 'reminders'

urlpatterns = [
    path('', views.reminder_list, name='list'),
    path('add/', views.add_reminder, name='add'),
    path('edit/<int:pk>/', views.edit_reminder, name='edit'),
    path('delete/<int:pk>/', views.delete_reminder, name='delete'),
    path('complete/<int:pk>/', views.complete_reminder, name='complete'),
]
