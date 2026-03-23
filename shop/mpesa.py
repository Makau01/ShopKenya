
import requests, base64, json
from datetime import datetime
from django.conf import settings
from .credentials import MpesaC2bCredential, get_access_token as get_token, get_lipa_password

def get_access_token():
    return get_token()

def stk_push(phone, amount, order_id):
    """Initiate M-Pesa STK Push (Lipa Na M-Pesa Online)"""
    access_token = get_access_token()
    password, timestamp, shortcode = get_lipa_password()
    
    api_url = 'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    if settings.MPESA_ENVIRONMENT == 'production':
        api_url = 'https://api.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    
    headers = {'Authorization': f'Bearer {access_token}', 'Content-Type': 'application/json'}
    payload = {
        'BusinessShortCode': shortcode,
        'Password': password,
        'Timestamp': timestamp,
        'TransactionType': 'CustomerPayBillOnline',
        'Amount': int(amount),
        'PartyA': phone,
        'PartyB': shortcode,
        'PhoneNumber': phone,
        'CallBackURL': MpesaC2bCredential.callback_url,
        'AccountReference': f'Order-{order_id}',
        'TransactionDesc': f'Payment for Order #{order_id}',
    }
    r = requests.post(api_url, json=payload, headers=headers)
    return r.json()
