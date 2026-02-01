from django.db import models
from django.contrib.auth.models import AbstractUser
from .managers import CostumUserManager
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
# Create your models here.

class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(_("email address"),unique=True)
    is_vendor = models.BooleanField(default=False)
    is_vendor_approved = models.BooleanField(default=False)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS =[]
    objects = CostumUserManager()
    
    def __str__(self):
        return self.email
    
    def save(self, *args, **kwargs):

        if not self.is_vendor and self.is_vendor_approved:
            raise ValidationError("Cannot approve a user who is not a vendor.")
        super().save(*args, **kwargs)