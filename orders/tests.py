from django.test import TestCase
from .models import Order, OrderItem
from inventory.models import Inventory, Warehouse
from products.models import Product, Category
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
import threading
from django.test import TransactionTestCase 
from rest_framework.test import APIClient
import time


User = get_user_model()

class OrderModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="buyer@test.com", password="pass")
        self.cat = Category.objects.create(name="Books")
        self.product1 = Product.objects.create(owner=self.user, category=self.cat, name="Book A", price=100)
        self.product2 = Product.objects.create(owner=self.user, category=self.cat, name="Book B", price=200)
        
    def test_order_item_total_price(self):
        order = Order.objects.create(user = self.user)
        item = OrderItem.objects.create(order = order, product=self.product1, quantity=3, price=100)
        
        self.assertEqual(item.total_price, 300)
        
    def test_order_calculate_total_property(self):
        order = Order.objects.create(user=self.user)
        OrderItem.objects.create(order=order, product=self.product1, quantity=1, price=100)
        OrderItem.objects.create(order=order, product=self.product2, quantity=2, price=200)
        
        self.assertEqual(order.calculate_total, 500)





class OrderIntegrationTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="customer@test.com", password="password123")
        self.category = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(
            owner=self.user, category=self.category, name="Laptop", price=1000
        )
        self.warehouse = Warehouse.objects.create(name="Main", location="Cairo")
        self.inventory = Inventory.objects.create(
            product=self.product, warehouse=self.warehouse, quantity=5
        )
        
        self.client.force_authenticate(user=self.user)
        self.url = reverse('orders:order-create')
        
    def test_create_complete_order_flow(self):
        
        data = {
            "items":[
                {"product_id":self.product.id, "quantity":2}
            ]
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 3)
        
        order = Order.objects.get(id=response.data['id'])
        self.assertEqual(order.user, self.user)
        
        
        self.assertEqual(float(order.total_price), 2000.00)
        
        self.assertEqual(order.items.count(), 1)
    
    
    def test_reduce_stock_insufficient(self):
        
        data = {
            "items":[
                {"product_id":self.product.id, "quantity":10}
            ]
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code , status.HTTP_400_BAD_REQUEST)
        
        self.inventory.refresh_from_db()
        
        self.assertEqual(self.inventory.quantity, 5)
        
        self.assertEqual(Order.objects.count(), 0)
        
        
        
        
        
        
        
class OrderConcurrencyTest(TransactionTestCase):
    def setUp(self):
        self.seller = User.objects.create_user(email='seller@test.com', password='password')
        self.category = Category.objects.create(name="Tech")
        self.product = Product.objects.create(
            name="PS5 Console", 
            price=500.00, 
            category=self.category,
            owner=self.seller
        )
        self.warehouse = Warehouse.objects.create(name="Main Hub")
        
        
        self.inventory = Inventory.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            quantity=1, 
            is_active=True
        )

        self.url = reverse('orders:order-create')
        
    def buy_product(self, user_email, results):
        
        client = APIClient()
        user = User.objects.create_user(email=user_email, password='password')
        client.force_authenticate(user=user)
        
        data = {
            "items":[{"product_id":self.product.id, "quantity":1}]
        }
        
        try:
            response = client.post(self.url, data, format='json')
            results.append(response.status_code)
        except Exception as e:
            print(f"Error in thread: {e}")
            results.append(500)
            
    def test_race_condition_buy_last_item(self):
        
        results = []
        
        t1 = threading.Thread(target=self.buy_product, args=('buyer1@test.com', results))
        t2 = threading.Thread(target=self.buy_product, args=('buyer2@test.com', results))
        
        
        t1.start()
        time.sleep(0.1)
        t2.start()
        
        
        t1.join()
        t2.join()
        
        print(f"\nRace Condition Results: {results}")
        
        self.assertIn(201, results) 
        self.assertIn(400, results)
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 0)