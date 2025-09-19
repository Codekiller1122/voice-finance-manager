from django.urls import path
from . import views

urlpatterns = [
    path('accounts/', views.accounts_list),
    path('transactions/', views.transactions_list),
    path('add/', views.add_transaction),
    path('voice/', views.voice_entry),
    path('gather/', views.gather),
    path('sms/', views.sms_entry),
]
