from rest_framework import generics
from .models import Inventory
from .serializers import InventorySerializer
from .permissions import IsApprovedVendor
from django.core.cache import cache
from orders.mixins import ListCacheMixin

class InventoryListView(ListCacheMixin, generics.ListAPIView):
    serializer_class = InventorySerializer
    permission_classes = []  
    

    cache_prefix = "inventory_list"
    
    def get_queryset(self):

        return Inventory.objects.filter(is_active=True)



class InventoryCreateView(generics.CreateAPIView):
    serializer_class = InventorySerializer
    permission_classes = [IsApprovedVendor]

    def perform_create(self, serializer):
        serializer.save()

        cache.delete_pattern("inventory_list*")



class InventoryUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Inventory.objects.filter(is_active=True)
    serializer_class = InventorySerializer
    permission_classes = [IsApprovedVendor]

    def perform_update(self, serializer):
        serializer.save()
        cache.delete_pattern("inventory_list*")

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
        cache.delete_pattern("inventory_list*")
