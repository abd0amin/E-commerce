from rest_framework import serializers
from .models import Inventory, Warehouse
from products.models import Product

class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ["id", "name", "location", "is_active"]

class InventorySerializer(serializers.ModelSerializer):
    product = serializers.StringRelatedField(read_only=True)
    warehouse = serializers.StringRelatedField(read_only=True)


    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        write_only=True,
        source='product'
    )
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.filter(is_active=True),
        write_only=True,
        source='warehouse'
    )

    class Meta:
        model = Inventory
        fields = ["id", "product", "warehouse", "product_id", "warehouse_id", "quantity", "is_active"]
        read_only_fields = ["is_active"]

    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("Quantity cannot be negative")
        return value
