from django.conf import settings
from rest_framework.permissions import BasePermission


class IsHost(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and user.user_type == 'host' and not user.is_staff


def is_main_host(user):
    return bool(settings.MAIN_HOST_USERNAME) and user.get_username() == settings.MAIN_HOST_USERNAME
