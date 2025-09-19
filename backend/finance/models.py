from django.db import models

class Account(models.Model):
    name = models.CharField(max_length=200, default='Primary')
    owner = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class Transaction(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    amount_cents = models.IntegerField()  # negative for expense, positive for income
    category = models.CharField(max_length=100, blank=True, null=True)
    memo = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def amount_display(self):
        return f'${self.amount_cents/100:.2f}'
    def __str__(self):
        return f'{self.amount_display()} - {self.category or "uncategorized"}'
