
import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import *
from .mpesa import stk_push

def _get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart

def welcome(request):
    return render(request, 'shop/welcome.html')

def home(request):
    categories = Category.objects.all()
    featured = Product.objects.filter(available=True)[:8]
    return render(request, 'shop/home.html', {'categories': categories, 'featured': featured})

def product_list(request, category_slug=None):
    category = None
    products = Product.objects.filter(available=True)
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    q = request.GET.get('q')
    if q:
        products = products.filter(name__icontains=q)
    return render(request, 'shop/product_list.html', {'products': products, 'category': category})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    return render(request, 'shop/product_detail.html', {'product': product})

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = _get_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'{product.name} added to cart!')
    return redirect(request.META.get('HTTP_REFERER', '/home/'))

def cart_view(request):
    cart = _get_cart(request)
    return render(request, 'shop/cart.html', {'cart': cart})

def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    action = request.POST.get('action')
    if action == 'increase':
        item.quantity += 1; item.save()
    elif action == 'decrease':
        if item.quantity > 1: item.quantity -= 1; item.save()
        else: item.delete()
    elif action == 'remove':
        item.delete()
    return redirect('cart')

def checkout(request):
    cart = _get_cart(request)
    if not cart.items.exists():
        return redirect('cart')
    if request.method == 'POST':
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=request.POST['full_name'],
            phone=request.POST['phone'],
            address=request.POST['address'],
            total=cart.total,
        )
        for item in cart.items.all():
            OrderItem.objects.create(order=order, product=item.product, price=item.product.price, quantity=item.quantity)
        cart.items.all().delete()
        return redirect('pay_order', order_id=order.id)
    return render(request, 'shop/checkout.html', {'cart': cart})

def pay_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/pay.html', {'order': order})

def initiate_mpesa(request, order_id):
    """AJAX endpoint to trigger M-Pesa STK push"""
    order = get_object_or_404(Order, id=order_id)
    phone = request.POST.get('phone', order.phone)
    # Format phone: 07... -> 2547...
    if phone.startswith('0'):
        phone = '254' + phone[1:]
    elif phone.startswith('+'):
        phone = phone[1:]
    try:
        response = stk_push(phone, order.total, order.id)
        if response.get('ResponseCode') == '0':
            MpesaTransaction.objects.create(
                order=order, phone=phone, amount=order.total,
                checkout_request_id=response['CheckoutRequestID'],
                merchant_request_id=response.get('MerchantRequestID', ''),
            )
            return JsonResponse({'success': True, 'message': 'STK push sent! Check your phone and enter your M-Pesa PIN.'})
        else:
            return JsonResponse({'success': False, 'message': response.get('errorMessage', 'Failed to initiate payment.')})
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})

@csrf_exempt
def mpesa_callback(request):
    """Callback URL for M-Pesa to confirm payment"""
    if request.method == 'POST':
        data = json.loads(request.body)
        callback = data.get('Body', {}).get('stkCallback', {})
        checkout_id = callback.get('CheckoutRequestID')
        result_code = callback.get('ResultCode')
        result_desc = callback.get('ResultDesc', '')
        try:
            txn = MpesaTransaction.objects.get(checkout_request_id=checkout_id)
            txn.result_code = result_code
            txn.result_desc = result_desc
            if result_code == 0:
                txn.is_successful = True
                items = callback.get('CallbackMetadata', {}).get('Item', [])
                for item in items:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        txn.mpesa_receipt = item['Value']
                txn.save()
                order = txn.order
                order.status = 'paid'
                order.mpesa_receipt = txn.mpesa_receipt
                order.save()
            else:
                txn.save()
        except MpesaTransaction.DoesNotExist:
            pass
    return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Accepted'})

def check_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return JsonResponse({'paid': order.status == 'paid', 'receipt': order.mpesa_receipt})

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username taken'); return redirect('register')
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        messages.success(request, 'Account created!'); return redirect('home')
    return render(request, 'shop/register.html')

def login_view(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST['username'], password=request.POST['password'])
        if user:
            login(request, user); return redirect('home')
        messages.error(request, 'Invalid credentials')
    return render(request, 'shop/login.html')

def logout_view(request):
    logout(request); return redirect('home')

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'shop/orders.html', {'orders': orders})

# Mpesa prompt
from django.http import HttpResponse
import requests
from requests.auth import HTTPBasicAuth
import json
from .credentials import get_access_token, get_lipa_password

from django.shortcuts import render, redirect
from django.contrib import messages



def token(request):
    consumer_key = 'AMfahVjb7CZGmOqafy9VOGylvBHxMWANcsQGEkmEpocAyYDM'
    consumer_secret = 'ePyWs1b97OgGqnAGZc1ReJQEstbAzPGCBStY9LGaMtCwKQDBPRajz7hRsJmGEH03'
    api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'

    r = requests.get(api_URL, auth=HTTPBasicAuth(
        consumer_key, consumer_secret))
    mpesa_access_token = json.loads(r.text)
    validated_mpesa_access_token = mpesa_access_token["access_token"]

    return render(request, 'token.html', {"token":validated_mpesa_access_token})



def pay(request):
    if request.method == "POST":
        phone = request.POST['phone']
        amount = request.POST['amount']
        access_token = get_access_token()
        api_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
        headers = {"Authorization": "Bearer %s" % access_token}
        decode_password, lipa_time, business_short_code = get_lipa_password()
        payload = {
            "BusinessShortCode": business_short_code,
            "Password": decode_password,
            "Timestamp": lipa_time,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,
            "PartyA": phone,
            "PartyB": business_short_code,
            "PhoneNumber": phone,
            "CallBackURL": "https://your-callback-url.com/callback",
            "AccountReference": "MYDUKa",
            "TransactionDesc": "Payment for order"
        }
        response = requests.post(api_url, json=payload, headers=headers)
        if response.status_code == 200:
            return HttpResponse("STK Push sent successfully")
        else:
            return HttpResponse("Failed to send STK Push")
    return render(request, 'pay.html', {'navbar':'stk'})


def stk(request):
    return render(request, 'pay.html', {'navbar':'stk'})