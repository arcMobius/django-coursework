"""Представление работ и обращений в API."""

from django.core.exceptions import ValidationError
from rest_framework import serializers

from .models import Artwork, Inquiry
from .validators import validate_sale_price


class ArtworkSerializer(serializers.ModelSerializer):
    """Описывает данные работы в запросах и ответах."""
    technique_name = serializers.CharField(source="technique.name", read_only=True)

    class Meta:
        model = Artwork
        fields = (
            "id", "title", "technique", "technique_name",
            "for_sale", "year", "price", "framed",
        )


    def validate(self, attrs):
        try:
            validate_sale_price(attrs.get("for_sale", False), attrs.get("price", 0))
        except ValidationError as exc:
            raise serializers.ValidationError({"price": exc.messages}) from exc
        return attrs


class InquirySerializer(serializers.ModelSerializer):
    """Проверяет и выводит обращения о покупке."""
    class Meta:
        model = Inquiry
        fields = ("id", "artwork", "owner", "message")
        read_only_fields = ("owner",)


    def validate_artwork(self, artwork):
        """Разрешает обращение только по работе в продаже."""
        if not artwork.for_sale:
            raise serializers.ValidationError(
                "Работа из личной коллекции не продаётся."
            )
        return artwork
