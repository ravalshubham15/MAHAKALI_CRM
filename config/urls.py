
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('accounts/', include('django.contrib.auth.urls')),

    # Custom Accounts
    path('accounts/', include('accounts.urls')),

    # Main Modules
    path('', include('dashboard.urls')),
    path('customers/', include('customers.urls')),
    path('payments/', include('payments.urls')),
    path('expenses/', include('expenses.urls')),
    path('invoices/', include('invoices.urls')),
    path('stock/', include('stock.urls')),
    path('reminders/', include('reminders.urls')),
    path('reports/', include('reports.urls')),
]
