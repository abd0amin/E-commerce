from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import Product, Category
from django.core.cache import cache


User = get_user_model()

class ProductFunctionalTest(APITestCase):

    def setUp(self):
        cache.clear()

        self.vendor = User.objects.create_user(
            email='hassan@test.com', 
            password='password123',
            is_vendor=True,
            is_vendor_approved=True
        )
        self.category = Category.objects.create(name="Electronics")
        

        self.client.force_authenticate(user=self.vendor)
        
        self.url = reverse('product-list-create') 

    def test_idempotent_product_creation_flow(self):
        
        
        product_data = {
            "name": "iPhone 15",
            "price": 1200.00,
            "category": self.category.id
        }
        headers = {'HTTP_X_IDEMPOTENCY_KEY': 'unique-order-101'}

        
        response1 = self.client.post(self.url, product_data, **headers)
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)
        self.assertNotIn('X-Result-From-Cache', response1) 

        
        response2 = self.client.post(self.url, product_data, **headers)
        
        
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1) 
        
        
        self.assertEqual(response2.get('X-Result-From-Cache'), 'True')
        
        print("\n✅ Functional Test Passed: Idempotency is working like a charm!")
        
        
        
    def test_customer_cannot_create_product(self):


        customer = User.objects.create_user(
            email='ziad@test.com',
            password='password123',
            is_vendor=False
        )
        self.client.force_authenticate(user=customer)

        
        data = {"name": "Hacker Item", "price": 99, "category": self.category.id}
        response = self.client.post(self.url, data)

        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Product.objects.count(), 0)

        print("\n✅ Security Test Passed: Customers are blocked from creating products!")