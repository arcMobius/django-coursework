"""Административная панель галереи."""

from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork, Inquiry, Technique
from .resources import ArtworkResource


class InquiryInline(admin.TabularInline):
    model = Inquiry
    fields = ("owner", "message")
    readonly_fields = fields
    extra = 0
    can_delete = False
    verbose_name = "Обращение"
    verbose_name_plural = "Обращения покупателей"

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Artwork)
class ArtworkAdmin(ExportMixin, SimpleHistoryAdmin):
    resource_classes = [ArtworkResource]
    export_formats = [XLSX]
    skip_export_form = True
    list_display = ("id", "title", "technique", "year", "price", "availability", "framed")
    list_select_related = ("technique",)
    search_fields = ("title", "technique__name")
    list_filter = ("technique", "for_sale", "framed")
    fieldsets = (
        ("Описание", {"fields": ("title", "technique", "year", "framed")}),
        ("Продажа", {"fields": ("for_sale", "price")}),
    )
    autocomplete_fields = ("technique",)
    inlines = [InquiryInline]

    @admin.display(description="Статус", ordering="for_sale")
    def availability(self, artwork):
        return "В продаже" if artwork.for_sale else "Личная коллекция"

    def has_export_permission(self, request):
        return self.has_view_or_change_permission(request)

    def get_export_queryset(self, request):
        return super().get_export_queryset(request).select_related("technique").order_by("pk")


@admin.register(Technique)
class TechniqueAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ("id", "artwork", "owner", "message")
    list_select_related = ("artwork", "owner")
    search_fields = ("artwork__title", "owner__username", "message")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
