"""Права на создание работ через API."""

from rest_framework.permissions import BasePermission


class CanAddArtwork(BasePermission):
    """Разрешить создание работы сотруднику с правом add_artwork."""

    def has_permission(self, request, view):
        return request.user.is_staff and request.user.has_perm("gallery.add_artwork")
