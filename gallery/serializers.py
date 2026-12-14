"""Представление работ в API."""

from rest_framework import serializers

from .models import Artwork


class ArtworkSerializer(serializers.ModelSerializer):
    technique_name = serializers.CharField(source="technique.name", read_only=True)

    class Meta:
        model = Artwork
        fields = (
            "id", "title", "technique", "technique_name",
            "for_sale", "year", "price", "framed",
        )
