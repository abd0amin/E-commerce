from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse



User = get_user_model()

class UserModelTest(TestCase):
    def test_create_user_with_email_successful(self):
        user = User.objects.create_user(email="test@example.com", password="password123")
        self.assertTrue(user.email, "test@example.com")
        self.assertFalse(user.is_vendor)
        
    def test_user_str_returns_email(self):
        user = User.objects.create_user(email="dev@test.com", password="password")

        self.assertEqual(str(user), "dev@test.com")
        

class UserSecurityTest(TestCase):

    def test_prevent_approval_for_non_vendors(self):


        user = User.objects.create_user(email="normal_guy@test.com", password="password")
        

        user.is_vendor_approved = True
        

        with self.assertRaises(ValidationError):
            user.save()

    def test_allow_approval_for_real_vendors(self):

        vendor = User.objects.create_user(email="real_vendor@test.com", password="password", is_vendor=True)
        vendor.is_vendor_approved = True
        

        try:
            vendor.save()
        except ValidationError:
            self.fail("ValidationError was raised unexpectedly!")
            
            
            
            
            
class AccountsIntegrationTest(APITestCase):
    def test_user_registration(self):
        url = reverse('register')
        data = {
            "email": "newuser@test.com",
            "password": "strongpassword123",
            "password2": "strongpassword123",
            "first_name": "Ahmed"
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="newuser@test.com")
        self.assertEqual(user.first_name, "Ahmed")
        
        self.assertNotEqual(user.password, "strongpassword123")
        self.assertTrue(user.check_password("strongpassword123"))
        
    def test_vendor_approval_logic(self):
        vendor = User.objects.create_user(
            email='candidate@test.com', password='password', is_vendor=True, is_vendor_approved=False
        )
        
        self.client.force_authenticate(user=vendor)
        product_url = reverse('product-list-create')
        data = {"name": "Test", "price": 10, "category": 1}
        
        response = self.client.post(product_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        vendor.is_vendor_approved = True
        vendor.save()
        
        response = self.client.post(product_url, data, format='json')
        self.assertNotEqual(response.status_code, status.HTTP_403_FORBIDDEN)