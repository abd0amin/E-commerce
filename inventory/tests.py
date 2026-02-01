from django.core.exceptions import ValidationError
from django.test import TestCase
from products.models import Product, Category
from .models import Inventory, Warehouse
from django.contrib.auth import get_user_model


User = get_user_model()
class InventoryModelUnitTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="vendor@test.com", password="pass")
        self.cat = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(owner=self.user, category=self.cat, name="Laptop", price=1000)
        self.warehouse = Warehouse.objects.create(name="Main Hub", location="Cairo")
        self.inventory = Inventory.objects.create(product=self.product, warehouse=self.warehouse, quantity=10)
    def test_inventory_str(self):
        excepted = f"Laptop in Main Hub"
        self.assertEqual(str(self.inventory), excepted)
        
    def test_reduce_stock_success(self):
            
        self.inventory.reduce_stock(4)
        self.assertEqual(self.inventory.quantity, 6)
    
    def test_reduce_stock_insufficient(self):

        
        with self.assertRaises(ValidationError):
            self.inventory.reduce_stock(15)
            
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 10)

        
    def test_reduce_stock_to_zero(self):
        
        self.inventory.reduce_stock(10)
        self.assertEqual(self.inventory.quantity, 0)
        
        



