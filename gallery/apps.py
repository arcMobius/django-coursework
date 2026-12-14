"""Настройки приложения галереи."""

from django.apps import AppConfig


class GalleryConfig(AppConfig):
    """Настройки приложения и тип первичного ключа."""
    default_auto_field = "django.db.models.AutoField"
    name = "gallery"
