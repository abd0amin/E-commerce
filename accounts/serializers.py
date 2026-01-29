from rest_framework import serializers
from .models import CustomUser
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)

        
    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        return attrs
    def create(self, validated_data):
        validated_data.pop("password2")
        user = CustomUser.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
        )
        return user
    def to_representation(self, instance):
        token = RefreshToken.for_user(instance)
        return {
            "email":instance.email,
            "access":str(token.access_token),
            "refresh":str(token)
        }

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only = True)
    def validate(self, attrs):
        user = authenticate(email=attrs['email'],
                            password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials')
        if not user.is_active:
            raise serializers.ValidationError('User account is disabled')
        attrs['user'] = user
        return attrs
    def to_representation(self, instance):
        user = self.validated_data['user']
        token = RefreshToken.for_user(user)
        return {
            "email": user.email,
            "access": str(token.access_token),
            "refresh": str(token),
        }

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['email','first_name','last_name']
        read_only_fields = ['email','first_name','last_name']  # صح 👍

        
class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    def validate(self, attrs):
        self.token = RefreshToken(attrs['refresh'])
        return attrs
    def save(self, **kwargs):
        self.token.blacklist()
class VendorRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'is_vendor', 'is_vendor_approved']
        read_only_fields = ['id', 'email', 'is_vendor_approved']  # اليوزر يقدر يغير is_vendor فقط

    def update(self, instance, validated_data):
        instance.is_vendor = True  
        instance.save()
        return instance

class VendorApproveSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'is_vendor', 'is_vendor_approved']
        read_only_fields = ['id', 'email', 'is_vendor']

    def update(self, instance, validated_data):
        instance.is_vendor_approved = True
        instance.save()
        return instance
