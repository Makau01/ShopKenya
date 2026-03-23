#!/usr/bin/env python
import os
import sys
import django
from django.conf import settings

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(__file__))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopproject.settings')
django.setup()

import requests
from shop.models import Product, Category

def download_image(url, filepath):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            print(f"Downloaded {filepath}")
        else:
            print(f"Failed to download {url}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")

# Base directory
media_root = settings.MEDIA_ROOT

# Download category images
categories = Category.objects.all()
category_images = {
    'Electronics': 'https://loremflickr.com/400/300/electronics',
    'Clothes': 'https://loremflickr.com/400/300/fashion',
    'Shoes': 'https://loremflickr.com/400/300/shoes',
    'Home & Garden': 'https://loremflickr.com/400/300/home',
    'Books': 'https://loremflickr.com/400/300/books',
}

for category in categories:
    if category.name in category_images:
        filepath = os.path.join(media_root, 'categories', f"{category.slug}.jpg")
        download_image(category_images[category.name], filepath)
        category.image = f"categories/{category.slug}.jpg"
        category.save()

# Download product images with specific keywords
product_images = {
    'iPhone 15 pro': 'https://loremflickr.com/300/300/iphone',
    'Samsung Galaxy S24': 'https://loremflickr.com/300/300/smartphone',
    'MacBook Pro 16"': 'https://loremflickr.com/300/300/laptop',
    'Dell XPS 13': 'https://loremflickr.com/300/300/laptop',
    'Sony WH-1000XM5': 'https://loremflickr.com/300/300/headphones',
    'Apple AirPods Pro': 'https://loremflickr.com/300/300/earbuds',
    'Samsung 55" 4K TV': 'https://loremflickr.com/300/300/tv',
    'Nintendo Switch OLED': 'https://loremflickr.com/300/300/gaming',
    'Canon EOS R5': 'https://loremflickr.com/300/300/camera',
    'GoPro HERO11': 'https://loremflickr.com/300/300/camera',
    'Apple Watch Series 9': 'https://loremflickr.com/300/300/smartwatch',
    'Fitbit Charge 6': 'https://loremflickr.com/300/300/fitness',
    'Amazon Echo Dot': 'https://loremflickr.com/300/300/speaker',
    'Google Nest Hub': 'https://loremflickr.com/300/300/smart+home',
    'Raspberry Pi 5': 'https://loremflickr.com/300/300/computer',
    'Nike T-Shirt': 'https://loremflickr.com/300/300/tshirt',
    "Levi's Jeans": 'https://loremflickr.com/300/300/jeans',
    'Adidas Hoodie': 'https://loremflickr.com/300/300/hoodie',
    'Zara Dress': 'https://loremflickr.com/300/300/dress',
    'H&M Sweater': 'https://loremflickr.com/300/300/sweater',
    'Nike Air Max': 'https://loremflickr.com/300/300/sneakers',
    'Adidas Stan Smith': 'https://loremflickr.com/300/300/sneakers',
    'Converse Chuck Taylor': 'https://loremflickr.com/300/300/sneakers',
    'Timberland Boots': 'https://loremflickr.com/300/300/boots',
    'Vans Old Skool': 'https://loremflickr.com/300/300/sneakers',
    'IKEA Sofa': 'https://loremflickr.com/300/300/sofa',
    'Philips Lamp': 'https://loremflickr.com/300/300/lamp',
    'Bosch Drill': 'https://loremflickr.com/300/300/tools',
    'Garden Hose': 'https://loremflickr.com/300/300/garden',
    'Coffee Maker': 'https://loremflickr.com/300/300/kitchen',
    'Python Crash Course': 'https://loremflickr.com/300/300/book',
    'Django for Beginners': 'https://loremflickr.com/300/300/book',
    'The Pragmatic Programmer': 'https://loremflickr.com/300/300/book',
    'Clean Code': 'https://loremflickr.com/300/300/book',
    'Design Patterns': 'https://loremflickr.com/300/300/book',
}

products = Product.objects.all()
for product in products:
    if product.name in product_images:
        filepath = os.path.join(media_root, 'products', f"{product.slug}.jpg")
        download_image(product_images[product.name], filepath)
        product.image = f"products/{product.slug}.jpg"
        product.save()
        print(f"Updated image for {product.name}")
    else:
        print(f"No image URL for {product.name}")

print("Images updated successfully")