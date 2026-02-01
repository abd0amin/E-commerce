from django.test import TestCase
from .models import Order, OrderItem
from products.models import Product, Category
from django.contrib.auth import get_user_model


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

