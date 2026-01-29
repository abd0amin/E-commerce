from rest_framework import generics
from .models import Product
from .serializers import ProductListSerializer,ProductDetailSerializer,ProductCreateSerializer
from .permissions import IsApprovedVendor
from django.http import JsonResponse
from django.core.cache import cache
CACHE_TTL = 60 * 5
def test_cache(request):
    cache.set("hello", "from redis", timeout=60)
    value = cache.get("hello")
    return JsonResponse({"value": value})

class ProductListForUsers(generics.ListAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductListSerializer
    permission_classes = [] 
    def get_queryset(self):
        cache_key = "public_products"
        
        products = cache.get(cache_key)
        
        if products is None:
            print("DB->public ")
            products = list(Product.objects.filter(is_active=True))
            cache.set(cache_key,products,CACHE_TTL)
        else:
            print("Redis->public")
            
        return products
        
    

class ProductListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsApprovedVendor]

    def get_queryset(self):
        user = self.request.user
        cache_key = f"user_{user.id}_products"
        
        products = cache.get(cache_key)
        
        if products in None:
            products = list(Product.objects.filter(owner = user,is_active=True))
            cache.set(cache_key,products,CACHE_TTL)
        else:
            print("Redis → vendor")
            
        return products

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ProductCreateSerializer
        return ProductListSerializer

    def perform_create(self, serializer):
        product = serializer.save(owner=self.request.user)
        cache.delete("public_products")
        cache.delete(f"user_{self.request.user.id}_products")
        return product


class ProductRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = [IsApprovedVendor]
    def get_queryset(self):
        return Product.objects.filter(owner=self.request.user, is_active=True)
    
    def perform_update(self, serializer):
        product = serializer.save()
        cache.delete("public_products")
        cache.delete(f"user_{product.owner.id}_products")
        return product
        

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
        cache.delete("public_products")
        cache.delete(f"user_{instance.owner.id}_products")

