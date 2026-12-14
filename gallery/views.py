"""Представления API галереи."""

from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Artwork
from .serializers import ArtworkSerializer


class ArtworkViewSet(ReadOnlyModelViewSet):
    queryset = Artwork.objects.select_related("technique").order_by("title", "pk")
    serializer_class = ArtworkSerializer
    permission_classes = [AllowAny]
