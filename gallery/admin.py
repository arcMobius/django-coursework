"""Административная панель галереи."""

from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork
from .resources import ArtworkResource


@admin.register(Artwork)
class ArtworkAdmin(ExportMixin, SimpleHistoryAdmin):
    resource_classes = [ArtworkResource]
    export_formats = [XLSX]
    skip_export_form = True
    search_fields = ("title",)

    def has_export_permission(self, request):
        return self.has_view_or_change_permission(request)

    def get_export_queryset(self, request):
        return super().get_export_queryset(request).select_related("technique").order_by("pk")
