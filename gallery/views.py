"""Представления API галереи."""

from rest_framework import mixins
from rest_framework.authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet

from .models import Artwork, Inquiry
from .serializers import ArtworkSerializer, InquirySerializer


class CatalogPagination(PageNumberPagination):
    page_size = 10


class ArtworkViewSet(ReadOnlyModelViewSet):
    queryset = Artwork.objects.select_related("technique").order_by("title", "pk")
    serializer_class = ArtworkSerializer
    pagination_class = CatalogPagination
    permission_classes = [AllowAny]


class InquiryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    serializer_class = InquirySerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Inquiry.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
