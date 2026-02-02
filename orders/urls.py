from django.urls import path
from .views import (
    OrderCreateView,
    OrderListView,
    OrderDetailView,
    OrderUpdateDeleteView
)

app_name = 'orders'

urlpatterns = [
    path("", OrderListView.as_view(), name="order-list"),           # GET جميع الطلبات الخاصة بالمستخدم
    path("ordercreate/", OrderCreateView.as_view(), name="order-create"), # POST إنشاء طلب جديد
    path("<int:pk>/", OrderDetailView.as_view(), name="order-detail"), # GET تفاصيل طلب واحد
    path("<int:pk>/edit/", OrderUpdateDeleteView.as_view(), name="order-edit"), # PUT/PATCH تحديث / DELETE طلب
]
