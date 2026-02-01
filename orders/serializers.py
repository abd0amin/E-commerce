from django.forms import ValidationError
from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product
from inventory.models import Inventory
from django.db import transaction
from django.core.cache import cache
class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        source='product',  
        write_only=True
    )
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product_id', 'product_name', 'quantity', 'price', 'total_price']
        read_only_fields = ['id', 'product_name', 'total_price', 'price']


    def create(self, validated_data):
        product = validated_data['product']
        validated_data['price'] = product.price  
        return super().create(validated_data)

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'status', 'total_price', 'created_at', 'items']
        read_only_fields = ['id', 'user', 'total_price', 'created_at', 'status']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        user = self.context['request'].user
        

        with transaction.atomic():
            order = Order.objects.create(user=user, **validated_data)
            
            items_data.sort(key=lambda x: x['product'].id)
            
            
            for item_data in items_data:
                product = item_data['product']
                quantity = item_data['quantity']

                
                inventory = Inventory.objects.select_for_update().filter(
                    product=product,
                    is_active=True
                ).first()

                if not inventory or inventory.quantity < quantity:
                    raise serializers.ValidationError(
                        f"Not enough stock for {product.name}"
                    )

                
                try:
                    inventory.reduce_stock(quantity)
                except ValidationError as e:
                    raise serializers.ValidationError(str(e))

                
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
                
            
            order.total_price = order.calculate_total
            order.save()
            

        return order

