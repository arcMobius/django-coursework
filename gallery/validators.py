"""Проверки года и цены работы."""

from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_year(value):
    """Отклонить год позже текущего."""
    if value > timezone.localdate().year:
        raise ValidationError("Год создания не может быть в будущем.")


def validate_sale_price(for_sale, price):
    """Для работы в продаже требовать положительную цену."""
    if for_sale and price is not None and price <= 0:
        raise ValidationError("Укажите положительную цену для продажи.")
