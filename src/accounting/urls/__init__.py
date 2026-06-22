"""
Django Ledger created by Miguel Sanda <msanda@arrobalytics.com>.
Copyright© EDMA Group Inc licensed under the GPLv3 Agreement.

Contributions to this module:
Miguel Sanda <msanda@arrobalytics.com>
"""

from django.urls import path, include

from accounting import views

app_name = 'accounting'

urlpatterns = [
    path('entity/', include('accounting.urls.entity')),
    path('unit/', include('accounting.urls.unit')),
    path('financial-statement/', include('accounting.urls.financial_statement')),
    path('chart-of-accounts/', include('accounting.urls.chart_of_accounts')),
    path('account/', include('accounting.urls.account')),
    path('ledger/', include('accounting.urls.ledger')),
    path('journal-entry/', include('accounting.urls.journal_entry')),
    path('transactions/', include('accounting.urls.transactions')),
    path('invoice/', include('accounting.urls.invoice')),
    path('bill/', include('accounting.urls.bill')),
    path('purchase_order/', include('accounting.urls.purchase_order')),
    path('customer/', include('accounting.urls.customer')),
    path('customer-job/', include('accounting.urls.estimate')),
    path('vendor/', include('accounting.urls.vendor')),
    path('item/', include('accounting.urls.item')),
    path('bank-account/', include('accounting.urls.bank_account')),
    path('data-import/', include('accounting.urls.data_import')),
    path('closing_entry/', include('accounting.urls.closing_entry')),
    path('auth/', include('accounting.urls.auth')),
    path('feedback/', include('accounting.urls.feedback')),
    path('inventory/', include('accounting.urls.inventory')),
    path('home/', include('accounting.urls.home')),
    path('receipt/', include('accounting.urls.receipt')),
    path('api/', include('accounting.urls.djl_api')),
    path('', views.RootUrlView.as_view(), name='root'),
]
