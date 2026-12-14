"""Фильтры каталога по параметрам запроса."""

from django_filters import rest_framework as filters

from .models import Artwork


class ArtworkFilter(filters.FilterSet):
    """Фильтры каталога по параметрам из карточки варианта."""
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")

    class Meta:
        model = Artwork
        fields = ("technique", "year", "price_max", "framed", "for_sale")
