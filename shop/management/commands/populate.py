from django.core.management.base import BaseCommand
from shop.models import Category, Product
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Populate database with categories and products'

    def handle(self, *args, **options):
        # Create categories
        categories_data = [
            {'name': 'Electronics', 'slug': 'electronics'},
            {'name': 'Clothes', 'slug': 'clothes'},
            {'name': 'Shoes', 'slug': 'shoes'},
            {'name': 'Home & Garden', 'slug': 'home-garden'},
            {'name': 'Books', 'slug': 'books'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name']}
            )
            categories[cat_data['slug']] = category
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Electronics products
        electronics_products = [
            {'name': 'iPhone 15', 'description': 'Latest iPhone with advanced features', 'price': 999.99, 'stock': 50},
            {'name': 'Samsung Galaxy S24', 'description': 'High-end Android smartphone', 'price': 899.99, 'stock': 40},
            {'name': 'MacBook Pro 16"', 'description': 'Powerful laptop for professionals', 'price': 2499.99, 'stock': 20},
            {'name': 'Dell XPS 13', 'description': 'Ultra-portable laptop', 'price': 1299.99, 'stock': 30},
            {'name': 'Sony WH-1000XM5', 'description': 'Noise-cancelling wireless headphones', 'price': 349.99, 'stock': 60},
            {'name': 'Apple AirPods Pro', 'description': 'Wireless earbuds with active noise cancellation', 'price': 249.99, 'stock': 80},
            {'name': 'Samsung 55" 4K TV', 'description': 'Smart TV with stunning picture quality', 'price': 699.99, 'stock': 25},
            {'name': 'Nintendo Switch OLED', 'description': 'Handheld gaming console', 'price': 349.99, 'stock': 35},
            {'name': 'Canon EOS R5', 'description': 'Professional mirrorless camera', 'price': 3899.99, 'stock': 10},
            {'name': 'GoPro HERO11', 'description': 'Action camera for adventure', 'price': 399.99, 'stock': 45},
            {'name': 'Apple Watch Series 9', 'description': 'Smartwatch with health features', 'price': 399.99, 'stock': 55},
            {'name': 'Fitbit Charge 6', 'description': 'Fitness tracker', 'price': 149.99, 'stock': 70},
            {'name': 'Amazon Echo Dot', 'description': 'Smart speaker with Alexa', 'price': 49.99, 'stock': 100},
            {'name': 'Google Nest Hub', 'description': 'Smart display', 'price': 129.99, 'stock': 40},
            {'name': 'Raspberry Pi 5', 'description': 'Single-board computer', 'price': 79.99, 'stock': 30},
        ]

        # Clothes products
        clothes_products = [
            {'name': 'Nike T-Shirt', 'description': 'Comfortable cotton t-shirt', 'price': 29.99, 'stock': 100},
            {'name': 'Levi\'s Jeans', 'description': 'Classic blue jeans', 'price': 79.99, 'stock': 80},
            {'name': 'Adidas Hoodie', 'description': 'Warm and stylish hoodie', 'price': 59.99, 'stock': 60},
            {'name': 'Zara Dress', 'description': 'Elegant evening dress', 'price': 89.99, 'stock': 40},
            {'name': 'H&M Sweater', 'description': 'Cozy wool sweater', 'price': 49.99, 'stock': 70},
        ]

        # Shoes products
        shoes_products = [
            {'name': 'Nike Air Max', 'description': 'Comfortable running shoes', 'price': 129.99, 'stock': 50},
            {'name': 'Adidas Stan Smith', 'description': 'Classic sneakers', 'price': 89.99, 'stock': 60},
            {'name': 'Converse Chuck Taylor', 'description': 'Iconic high-top sneakers', 'price': 69.99, 'stock': 80},
            {'name': 'Timberland Boots', 'description': 'Durable work boots', 'price': 149.99, 'stock': 30},
            {'name': 'Vans Old Skool', 'description': 'Skateboarding shoes', 'price': 59.99, 'stock': 90},
        ]

        # Home & Garden products
        home_products = [
            {'name': 'IKEA Sofa', 'description': 'Comfortable 3-seater sofa', 'price': 499.99, 'stock': 20},
            {'name': 'Philips Lamp', 'description': 'LED desk lamp', 'price': 39.99, 'stock': 50},
            {'name': 'Bosch Drill', 'description': 'Cordless power drill', 'price': 99.99, 'stock': 40},
            {'name': 'Garden Hose', 'description': '50ft expandable garden hose', 'price': 24.99, 'stock': 60},
            {'name': 'Coffee Maker', 'description': 'Programmable coffee maker', 'price': 79.99, 'stock': 35},
        ]

        # Books products
        books_products = [
            {'name': 'Python Crash Course', 'description': 'Learn Python programming', 'price': 29.99, 'stock': 100},
            {'name': 'Django for Beginners', 'description': 'Introduction to Django web framework', 'price': 34.99, 'stock': 80},
            {'name': 'The Pragmatic Programmer', 'description': 'Software development best practices', 'price': 39.99, 'stock': 60},
            {'name': 'Clean Code', 'description': 'A handbook of agile software craftsmanship', 'price': 44.99, 'stock': 70},
            {'name': 'Design Patterns', 'description': 'Elements of reusable object-oriented software', 'price': 49.99, 'stock': 50},
        ]

        all_products = [
            (electronics_products, 'electronics'),
            (clothes_products, 'clothes'),
            (shoes_products, 'shoes'),
            (home_products, 'home-garden'),
            (books_products, 'books'),
        ]

        for products_list, cat_slug in all_products:
            category = categories[cat_slug]
            for prod_data in products_list:
                product, created = Product.objects.get_or_create(
                    slug=slugify(prod_data['name']),
                    defaults={
                        'category': category,
                        'name': prod_data['name'],
                        'description': prod_data['description'],
                        'price': prod_data['price'],
                        'stock': prod_data['stock'],
                        'available': True,
                    }
                )
                if created:
                    self.stdout.write(f'Created product: {product.name}')

        self.stdout.write('Database populated successfully!')