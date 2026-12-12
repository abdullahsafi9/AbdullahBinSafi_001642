from rest_framework.permissions import BasePermission, SAFE_METHODS


class PublicReadTokenWriteAdminDelete(BasePermission):
    """
    GET/HEAD/OPTIONS are public.
    POST/PUT/PATCH require an authenticated token user.
    DELETE is restricted to staff/admin users.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return bool(request.user and request.user.is_authenticated and request.user.is_staff)
        return bool(request.user and request.user.is_authenticated)
