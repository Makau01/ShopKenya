# ShopKenya - Django Online Shopping with M-Pesa

## Quick Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Configure M-Pesa
1. Get API credentials from https://developer.safaricom.co.ke
2. Update `shopproject/settings.py` with your keys:
   - MPESA_CONSUMER_KEY
   - MPESA_CONSUMER_SECRET
   - MPESA_CALLBACK_URL (must be publicly accessible)

## Add Products
1. Go to http://localhost:8000/admin/
2. Create categories and products

## How M-Pesa Payment Works
1. Customer clicks "Pay Now" on the payment page
2. STK Push is sent to their phone
3. Customer enters M-Pesa PIN
4. Payment is confirmed automatically via callback
