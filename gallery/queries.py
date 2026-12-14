"""Подборки работ из задания на Q-объекты."""

from decimal import Decimal

from django.db.models import Q

from .models import Artwork


NEW_FROM = 2025
AFFORDABLE = Decimal("50000.00")


def exhibition(technique_id):
    """Новые или оформленные в раму работы выбранной техники в продаже."""
    condition = (
        (Q(year__gte=NEW_FROM) | Q(framed=True))
        & Q(technique_id=technique_id)
        & ~Q(for_sale=False)
    )
    return Artwork.objects.filter(condition).order_by("pk")


def unframed():
    """Доступные по цене или новые работы в продаже без рамы."""
    condition = (
        (Q(price__lte=AFFORDABLE) | Q(year__gte=NEW_FROM))
        & Q(for_sale=True)
        & ~Q(framed=True)
    )
    return Artwork.objects.filter(condition).order_by("pk")
