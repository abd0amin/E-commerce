from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
# Create your tests here.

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