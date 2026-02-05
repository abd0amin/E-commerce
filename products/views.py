from rest_framework import generics
from .models import Product
from .serializers import ProductListSerializer, ProductDetailSerializer, ProductCreateSerializer
from .permissions import IsApprovedVendor
from django.http import JsonResponse
from django.core.cache import cache
from orders.mixins import ListCacheMixin 
from django.db import connection
import time

CACHE_TTL = 60 * 5


def clear_product_cache(user_id=None):

    cache.delete_pattern("public_products*")

    if user_id:
        cache.delete_pattern(f"vendor_products_{user_id}*")

def test_cache(request):
    cache.set("hello", "from redis", timeout=60)
    value = cache.get("hello")
    return JsonResponse({"value": value})


class ProductListForUsers(ListCacheMixin, generics.ListAPIView):
    queryset = Product.objects.filter(is_active=True).select_related('category', 'owner')
    serializer_class = ProductListSerializer
    permission_classes = []
    

    cache_prefix = "public_products"
    cache_timeout = 300
    
    def list(self, request):
        start_time = time.time() 
        initial_queries = len(connection.queries) 
        
        
        response = super().list(request)
        
        end_time = time.time()
        final_queries = len(connection.queries)
        
        print(f"--- Performance Report ---")
        print(f"Time Taken: {end_time - start_time:.4f} seconds")
        print(f"Queries Executed: {final_queries - initial_queries}")
        print(f"--------------------------")
        
        return response



class ProductListCreateView(ListCacheMixin, generics.ListCreateAPIView):
    permission_classes = [IsApprovedVendor]
    

    cache_prefix = "vendor_products"

    def get_queryset(self):

        return Product.objects.filter(owner=self.request.user, is_active=True).select_related('category')

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProductCreateSerializer
        return ProductListSerializer

    def perform_create(self, serializer):
        product = serializer.save(owner=self.request.user)

        clear_product_cache(self.request.user.id)
        return product



class ProductRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = [IsApprovedVendor]

    def get_queryset(self):
        return Product.objects.filter(owner=self.request.user, is_active=True)
    
    def perform_update(self, serializer):
        product = serializer.save()

        clear_product_cache(product.owner.id)
        return product
        
    def perform_destroy(self, instance):

        instance.is_active = False
        instance.save()

        clear_product_cache(instance.owner.id)

