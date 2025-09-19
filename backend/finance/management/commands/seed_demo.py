from django.core.management.base import BaseCommand
from finance.models import Account, Transaction
class Command(BaseCommand):
    help = 'Seed demo account and transactions'
    def handle(self, *args, **options):
        acct, _ = Account.objects.get_or_create(name='Primary', defaults={'owner':'Demo User'})
        Transaction.objects.create(account=acct, amount_cents=-1599, category='groceries', memo='Demo: supermarket')
        Transaction.objects.create(account=acct, amount_cents=-499, category='coffee', memo='Demo: coffee shop')
        Transaction.objects.create(account=acct, amount_cents=250000, category='salary', memo='Demo: salary')
        self.stdout.write(self.style.SUCCESS('Seeded account and transactions.'))
