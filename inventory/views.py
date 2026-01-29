from rest_framework import generics
from .models import Inventory
from .serializers import InventorySerializer
from .permissions import IsApprovedVendor
from django.core.cache import cache

class InventoryListView(generics.ListAPIView):
    serializer_class = InventorySerializer
    permission_classes = []  

    def get_queryset(self):
        cache_key = "inventory_list"

        data = cache.get(cache_key)

        if data is not None:
            print("Redis -> inventory")
            return data

        print("DB -> inventory")
        qs = list(Inventory.objects.filter(is_active=True))
        cache.set(cache_key, qs, timeout=120)
        return qs


class InventoryCreateView(generics.CreateAPIView):
    serializer_class = InventorySerializer
    permission_classes = [IsApprovedVendor]

    def perform_create(self, serializer):
        serializer.save()
        cache.delete("inventory_list")


class InventoryUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Inventory.objects.filter(is_active=True)
    serializer_class = InventorySerializer
    permission_classes = [IsApprovedVendor]

    def perform_update(self, serializer):
        serializer.save()
        cache.delete("inventory_list")

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
        cache.delete("inventory_list")
