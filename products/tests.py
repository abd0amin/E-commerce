from django.test import TestCase
from .models import Product, Category
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse



User = get_user_model()


class ProductModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="vendor@test.com", password="password123")
        self.category = Category.objects.create(name="Electronics")
        

        self.product = Product.objects.create(
            owner=self.user,
            category=self.category,
            name="Gaming Laptop",
            price=1500.00,
            description="High performance laptop"
        )
    
    def test_product_basic_info(self):
        self.assertEqual(self.product.owner.email, "vendor@test.com")
        self.assertEqual(self.product.category.name, "Electronics")
        
        
   
   
   
class ProductIntegrationTest(APITestCase):
    def setUp(self):
        
        self.vendor_a = User.objects.create_user(
            email='vendor_a@test.com', password='password', is_vendor=True, is_vendor_approved=True
        )
        self.vendor_b = User.objects.create_user(
            email='vendor_b@test.com', password='password', is_vendor=True, is_vendor_approved=True
        )

        
        self.category = Category.objects.create(name="Electronics")

    
        self.product_a = Product.objects.create(
            name="Laptop Dell",
            price=15000,
            category=self.category,
            owner=self.vendor_a,
            is_active=True
        )

        
        self.list_create_url = reverse('product-list-create') 
        self.detail_url = reverse('product-detail', kwargs={'pk': self.product_a.pk})
        
    def test_vendor_can_update_own_product(self):
        self.client.force_authenticate(user=self.vendor_a)
        data = {"name": "Laptop Dell G15 (Updated)"}
        response = self.client.patch(self.detail_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product_a.refresh_from_db()
        self.assertEqual(self.product_a.name, "Laptop Dell G15 (Updated)")
       
    
     
    def test_vendor_cannot_update_others_product(self):
        
        self.client.force_authenticate(user=self.vendor_b)
        data = {"name": "Hacked Product Name"}
        response = self.client.patch(self.detail_url, data, format='json')
        
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
        
        self.product_a.refresh_from_db()
        self.assertNotEqual(self.product_a.name, "Hacked Product Name")
        
        
    def test_unauthenticated_user_cannot_create_product(self):
        self.client.logout()
        
        data = {
            "name": "New Product",
            "price": 100,
            "category": self.category.id
        }
        response = self.client.post(self.list_create_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)