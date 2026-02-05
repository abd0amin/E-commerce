from django.urls import path
from .views import ProductListCreateView, ProductRetrieveUpdateDeleteView,test_cache, ProductListForUsers

urlpatterns = [
    path('product/', ProductListForUsers.as_view(), name='product-list-'),
    path('products/', ProductListCreateView.as_view(), name='product-list-create'),
    path('products/<int:pk>/', ProductRetrieveUpdateDeleteView.as_view(), name='product-detail'),
    path("test-cache/", test_cache),

]
