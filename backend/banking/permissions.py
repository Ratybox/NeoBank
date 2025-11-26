from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Permission pour les administrateurs uniquement"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.user_type == 'admin'


class IsBanquier(permissions.BasePermission):
    """Permission pour les banquiers uniquement"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.user_type == 'banquier'


class IsClient(permissions.BasePermission):
    """Permission pour les clients uniquement"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.user_type == 'client'


class IsAdminOrBanquier(permissions.BasePermission):
    """Permission pour admin ou banquier"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.user_type in ['admin', 'banquier']


class IsOwnerOrAdmin(permissions.BasePermission):
    """Permission pour le propriétaire de la ressource ou admin"""
    def has_object_permission(self, request, view, obj):
        if request.user.user_type == 'admin':
            return True
        # Pour les comptes bancaires
        if hasattr(obj, 'proprietaire'):
            return obj.proprietaire == request.user
        # Pour les transactions
        if hasattr(obj, 'compte_source'):
            return obj.compte_source.proprietaire == request.user
        return False


class IsOwnerCompteOrStaff(permissions.BasePermission):
    """Permission pour le propriétaire du compte ou staff (banquier/admin)"""
    def has_object_permission(self, request, view, obj):
        if request.user.user_type in ['admin', 'banquier']:
            return True
        if hasattr(obj, 'proprietaire'):
            return obj.proprietaire == request.user
        if hasattr(obj, 'compte_source'):
            return obj.compte_source.proprietaire == request.user
        if hasattr(obj, 'client'):
            return obj.client == request.user
        return False
