from django.contrib import admin
from .models import Account, Transaction
@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('id','name','owner','created_at')
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id','account','amount_cents','category','memo','created_at')
