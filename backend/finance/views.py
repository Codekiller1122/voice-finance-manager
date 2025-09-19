import re, json, uuid
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from .models import Account, Transaction
from .serializers import AccountSerializer, TransactionSerializer
from django.conf import settings
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client

@api_view(['GET'])
def accounts_list(request):
    qs = Account.objects.all()
    return JsonResponse(AccountSerializer(qs, many=True).data, safe=False)

@api_view(['GET'])
def transactions_list(request):
    qs = Transaction.objects.all().order_by('-created_at')[:200]
    return JsonResponse(TransactionSerializer(qs, many=True).data, safe=False)

@api_view(['POST'])
def add_transaction(request):
    data = request.data
    account_id = data.get('account_id')
    amount = data.get('amount')  # float
    category = data.get('category','')
    memo = data.get('memo','')
    acct = Account.objects.get(id=account_id)
    cents = int(round(float(amount) * 100))
    tx = Transaction.objects.create(account=acct, amount_cents=cents, category=category, memo=memo)
    return JsonResponse(TransactionSerializer(tx).data)

@csrf_exempt
def voice_entry(request):
    # Twilio webhook to accept voice input for transactions
    resp = VoiceResponse()
    resp.say('Welcome to Voice Finance. Please say: I spent twenty dollars on groceries, or say income received.')
    gather = Gather(input='speech dtmf', timeout=6, action='/api/gather/', method='POST')
    resp.append(gather)
    resp.say('No input received. Goodbye.')
    return HttpResponse(str(resp), content_type='text/xml')

@csrf_exempt
def gather(request):
    # Very simple speech parser: find amount and category keywords, create transaction as expense
    speech = request.POST.get('SpeechResult','').lower()
    from_number = request.POST.get('From','')
    # find amount like 20 or 20.50 or 'twenty' (we'll try numeric)
    m = re.search(r'\$?([0-9]+(?:\.[0-9]{1,2})?)', speech)
    amount = 0.0
    if m:
        amount = float(m.group(1))
    else:
        # try to map word numbers for common amounts (simple)
        words_to_nums = {'ten':10,'twenty':20,'thirty':30,'forty':40,'fifty':50,'one':1,'two':2,'three':3,'five':5,'hundred':100}
        for w,n in words_to_nums.items():
            if w in speech:
                amount = n
                break
    # category detection
    categories = ['groceries','food','rent','coffee','transport','taxi','uber','salary','income','bills','utilities','shopping']
    category = None
    for c in categories:
        if c in speech:
            category = c
            break
    # default account
    acct = Account.objects.first()
    if not acct:
        acct = Account.objects.create(name='Primary')
    # create expense as negative amount
    cents = int(round(amount * 100))
    if 'income' in speech or 'received' in speech or 'pay' in speech and amount>0:
        cents = int(round(amount * 100))
    else:
        cents = -abs(cents)
    tx = Transaction.objects.create(account=acct, amount_cents=cents, category=category or 'uncategorized', memo=speech[:200])
    # respond
    resp = VoiceResponse()
    resp.say(f'Recorded {"income" if tx.amount_cents>0 else "expense"} of {abs(tx.amount_cents)/100:.2f} dollars in category {tx.category}. Thank you.')
    return HttpResponse(str(resp), content_type='text/xml')

@csrf_exempt
def sms_entry(request):
    # Twilio will POST SMS messages here containing expense info, e.g. "spent 12.50 groceries"
    body = request.POST.get('Body','').lower()
    from_number = request.POST.get('From','')
    m = re.search(r'([0-9]+(?:\.[0-9]{1,2})?)', body)
    amount = 0.0
    if m:
        amount = float(m.group(1))
    categories = ['groceries','food','rent','coffee','transport','taxi','uber','salary','income','bills','utilities','shopping']
    category = None
    for c in categories:
        if c in body:
            category = c
            break
    acct = Account.objects.first()
    if not acct:
        acct = Account.objects.create(name='Primary')
    cents = int(round(amount * 100))
    if 'income' in body or 'received' in body:
        cents = cents
    else:
        cents = -abs(cents)
    tx = Transaction.objects.create(account=acct, amount_cents=cents, category=category or 'uncategorized', memo=body[:200])
    # reply SMS
    client = None
    if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_PHONE_NUMBER:
        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            client.messages.create(body=f'Recorded {"income" if tx.amount_cents>0 else "expense"} of ${abs(tx.amount_cents)/100:.2f} in {tx.category}.', to=from_number, from_=settings.TWILIO_PHONE_NUMBER)
        except Exception:
            pass
    return JsonResponse({'status':'ok','transaction': TransactionSerializer(tx).data})
