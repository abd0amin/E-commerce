from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RegisterSerializer, LoginSerializer,ProfileSerializer,LogoutSerializer,VendorRequestSerializer,VendorApproveSerializer
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated,IsAdminUser
from django.shortcuts import get_object_or_404
from .models import CustomUser
#from drf_spectacular.utils import extend_schema, OpenApiParameter


class RegisterView(GenericAPIView): 
    permission_classes = []  
    serializer_class = RegisterSerializer 
    
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(GenericAPIView):
    permission_classes = []  
    serializer_class = LoginSerializer 

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProfileView(generics.RetrieveAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user
class LogoutView(GenericAPIView): # غيرنا دي لـ Generic
    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer # عشان الـ Swagger يطلب منك الـ refresh token

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(
            {"detail": "Successfully logged out"},
            status=status.HTTP_204_NO_CONTENT
        )

class VendorRequestView(generics.UpdateAPIView):
    serializer_class = VendorRequestSerializer
    permission_classes = [IsAuthenticated]  
    lookup_field = 'pk'

    def get_queryset(self):
        return CustomUser.objects.filter(pk=self.request.user.pk)
    

class VendorApproveView(generics.UpdateAPIView):
    serializer_class = VendorApproveSerializer
    permission_classes = [IsAdminUser]  
    queryset = CustomUser.objects.filter(is_vendor=True)
    lookup_field = 'pk'
