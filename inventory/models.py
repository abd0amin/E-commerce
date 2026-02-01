from django.db import models
from django.core.exceptions import ValidationError
from products.models import Product

class Warehouse(models.Model):
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Inventory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="inventories")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="inventories")
    quantity = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)  # Soft delete

    def __str__(self):
        return f"{self.product.name} in {self.warehouse.name}"
    
    def reduce_stock(self, amount):

        if amount > self.quantity:
            raise ValidationError("it`s not avilable")
        self.quantity -= amount
        self.save()
