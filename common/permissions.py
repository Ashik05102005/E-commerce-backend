from rest_framework.permissions import BasePermission , SAFE_METHODS

class IsAdminGroup(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.groups.filter(name='Admin').exists())
            
class IsCustomerGroup(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.groups.filter(name='Customer').exists())

class IsReviewOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_authenticated :
            if request.method in SAFE_METHODS:
                return True
            return obj.user == request.user
