"""
Custom permissions for the API.
"""

from rest_framework import permissions


class IsAdminOrAuthenticatedWrite(permissions.BasePermission):
    """
    Custom permission:
    - Read (GET, HEAD, OPTIONS): Any authenticated user
    - Create (POST), Update (PUT, PATCH): Any authenticated user
    - Delete (DELETE): Admin only
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        # Read permissions for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return True

        # Create/Update permissions for any authenticated user
        if request.method in ["POST", "PUT", "PATCH"]:
            return True

        # Delete permissions only for admin users
        if request.method == "DELETE":
            return request.user.is_staff

        return False

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False

        # Read permissions for any authenticated user
        if request.method in permissions.SAFE_METHODS:
            return True

        # Create/Update permissions for any authenticated user
        if request.method in ["POST", "PUT", "PATCH"]:
            return True

        # Delete permissions only for admin users
        if request.method == "DELETE":
            return request.user.is_staff

        return False


class IsAdminUser(permissions.BasePermission):
    """
    Allows access only to admin users.
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_staff
