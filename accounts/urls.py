from django.urls import path
from .views import RegisterView, LoginView,ProfileView,LogoutView,VendorRequestView,VendorApproveView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path("me/", ProfileView.as_view(), name="profile"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path('vendor/request/', VendorRequestView.as_view(), name='vendor-request'),
    path('vendor/approve/<int:user_id>/', VendorApproveView.as_view(), name='approve-vendor'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
