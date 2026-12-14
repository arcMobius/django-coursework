"""Представления API галереи."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet

from .filters import ArtworkFilter
from .models import Artwork, Inquiry
from .permissions import CanAddArtwork
from .serializers import ArtworkSerializer, InquirySerializer


class CatalogPagination(PageNumberPagination):
    page_size = 10


class ArtworkViewSet(mixins.CreateModelMixin, ReadOnlyModelViewSet):
    queryset = Artwork.objects.select_related("technique").order_by("title", "pk")
    serializer_class = ArtworkSerializer
    pagination_class = CatalogPagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["title"]
    filterset_class = ArtworkFilter
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]

    def get_permissions(self):
        if self.action == "create":
            return [CanAddArtwork()]
        return super().get_permissions()


    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "for_sale":
            queryset = queryset.filter(for_sale=True)
        return queryset

    @action(detail=False, methods=["get"], url_path="for-sale")
    def for_sale(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)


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
