from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from .models import Order
from .serializers import OrderSerializer
from django.core.cache import cache
from .permissions import IsOrderOwnerOrAdmin


class OrderCreateView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        order = serializer.save()
        cache.delete(f"user_orders_{order.user.id}")



class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user=self.request.user
        cache_key = f"user_orders_{user.id}"
        
        data = cache.get(cache_key)
        if data:
            return data
        
        qs = list(Order.objects.filter(user=user))
        cache.set(cache_key, qs, 120)
        return qs


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsOrderOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(user=user)

class OrderUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsOrderOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(user=user).exclude(status="cancelled")

    def perform_destroy(self, instance):
        instance.status = "cancelled"
        instance.save()
        cache.delete(f"user_orders_{instance.user.id}")

