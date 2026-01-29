from rest_framework.permissions import BasePermission


class IsOwnerOrReadOnly(BasePermission):
    
    def has_object_permission(self, request, view, obj):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if request.user.is_staff:
            return True
        
        return obj.owner == request.user
class IsApprovedVendor(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.is_vendor
            and request.user.is_vendor_approved
        )