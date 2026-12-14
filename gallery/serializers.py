"""Представление работ и обращений в API."""

from rest_framework import serializers

from .models import Artwork, Inquiry


class ArtworkSerializer(serializers.ModelSerializer):
    technique_name = serializers.CharField(source="technique.name", read_only=True)

    class Meta:
        model = Artwork
        fields = (
            "id", "title", "technique", "technique_name",
            "for_sale", "year", "price", "framed",
        )


class InquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = Inquiry
        fields = ("id", "artwork", "owner", "message")
        read_only_fields = ("owner",)


    def validate_artwork(self, artwork):
        if not artwork.for_sale:
            raise serializers.ValidationError(
                "Работа из личной коллекции не продаётся."
            )
        return artwork
