from rest_framework import serializers
from .models import Product
class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "name",
            "description",
            "price",
            "category"
        ]
    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError("Category is not active")
        return value
class ProductListSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    owner = serializers.StringRelatedField()
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "category",
            "owner"
        ]
        
class ProductDetailSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    owner = serializers.StringRelatedField()

    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = [
            "owner",
            "is_active",
            "created_at",
            "updated_at"
        ]