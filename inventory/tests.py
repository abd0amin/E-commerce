from django.core.exceptions import ValidationError
from django.test import TestCase
from products.models import Product, Category
from .models import Inventory, Warehouse
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from rest_framework.authtoken.models import Token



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
        
        


class InventoryIntegrationTest(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            email='admin@example.com', 
            password='adminpassword',
            #is_staff=True,
            #is_superuser=True,
            is_vendor=True,
            is_vendor_approved=True
            )
        #token = Token.objects.create(user=self.admin_user)
        #self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        self.client.force_authenticate(user=self.admin_user)
        self.category = Category.objects.create(name="Home Appliances")
        self.product = Product.objects.create(
            name="Air Fryer", 
            price=2000.00, 
            category=self.category,
            owner=self.admin_user
        )
        self.warehouse = Warehouse.objects.create(name="Giza Warehouse")
        self.inventory = Inventory.objects.create(
            product=self.product,
            warehouse=self.warehouse,
            quantity=50,
            is_active=True
        )
        
        self.list_url = reverse('inventory:inventory-list')
        self.detail_url = reverse('inventory:inventory-detail', kwargs={'pk': self.inventory.pk})
        
    def test_update_inventory_quantity(self):
        data = {"quantity": 100}
            
        #بنستخدم patch للتعديل الجزئي
        response = self.client.patch(self.detail_url, data, format='json')
            
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 100)
        
    def test_deactivate_inventory(self):
        data = {"is_active": False}
        
        response = self.client.delete(self.detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.inventory.refresh_from_db()
        self.assertFalse(self.inventory.is_active)
        
    
    def test_prevent_duplicate_inventory_record(self):
        data = {
            "product": self.product.id,
            "warehouse": self.warehouse.id,
            "quantity": 10
        }
        
        create_url = reverse('inventory:inventory-create')
        response = self.client.post(create_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)