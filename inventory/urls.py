from django.urls import path
from .views import InventoryListView, InventoryCreateView, InventoryUpdateDeleteView

urlpatterns = [
    path('', InventoryListView.as_view(), name='inventory-list'),  # list
    path('create/', InventoryCreateView.as_view(), name='inventory-create'),  # create
    path('<int:pk>/', InventoryUpdateDeleteView.as_view(), name='inventory-detail'),  # update/delete
]