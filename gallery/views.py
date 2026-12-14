"""Представления API галереи."""

from collections.abc import Mapping

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet

from .filters import ArtworkFilter
from .models import Artwork, Inquiry
from .permissions import CanAddArtwork
from .serializers import ArtworkSerializer, InquirySerializer


class CatalogPagination(PageNumberPagination):
    """Разбивает каталог на страницы по десять работ."""
    page_size = 10


class ArtworkViewSet(mixins.CreateModelMixin, ReadOnlyModelViewSet):
    """Выдаёт каталог и принимает новые работы от сотрудников."""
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
        technique_id = self.kwargs.get("technique_id")
        if technique_id is not None:
            queryset = queryset.filter(technique_id=technique_id)

        if self.action in {"list", "for_sale"}:
            raw_year = self.request.query_params.get("min_year")
            if raw_year is not None:
                if not raw_year.isascii() or not raw_year.isdecimal() or len(raw_year) > 4:
                    raise ValidationError({"min_year": "Укажите целый год от 1 до 9999."})
                year = int(raw_year)
                if year < 1:
                    raise ValidationError({"min_year": "Укажите целый год от 1 до 9999."})
                queryset = queryset.filter(year__gte=year)

        if self.action == "for_sale":
            queryset = queryset.filter(for_sale=True)
        return queryset

    @action(detail=False, methods=["get"], url_path="for-sale")
    def for_sale(self, request, *args, **kwargs):
        """Возвращает подборку работ в продаже."""
        return self.list(request, *args, **kwargs)


    @action(
        detail=True,
        methods=["post"],
        url_path="create-inquiries",
        serializer_class=InquirySerializer,
        permission_classes=[IsAuthenticated],
    )
    def create_inquiries(self, request, *args, **kwargs):
        """Создаёт обращение по работе из адреса запроса."""
        artwork = self.get_object()
        if not isinstance(request.data, Mapping):
            raise ValidationError({"non_field_errors": ["Ожидается объект с полем message."]})
        data = request.data.copy()
        data["artwork"] = artwork.pk
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class InquiryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    """Даёт покупателю доступ к его обращениям."""
    serializer_class = InquirySerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Inquiry.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
