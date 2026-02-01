from django.test import TestCase
from .models import Product, Category
from django.contrib.auth import get_user_model
# Create your tests here.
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
        
        
   