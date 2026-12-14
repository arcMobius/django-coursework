"""Колонки выгрузки каталога в Excel."""

from import_export import fields, resources, widgets

from .models import Artwork


class ArtworkResource(resources.ModelResource):
    id = fields.Field(
        attribute="id", column_name="ID", widget=widgets.IntegerWidget(coerce_to_string=False)
    )
    title = fields.Field(attribute="title", column_name="Работа")
    technique = fields.Field(column_name="Техника")
    year = fields.Field(
        attribute="year", column_name="Год", widget=widgets.IntegerWidget(coerce_to_string=False)
    )
    price = fields.Field(
        attribute="price",
        column_name="Цена, руб.",
        widget=widgets.DecimalWidget(coerce_to_string=False),
    )
    for_sale = fields.Field(column_name="Статус")
    framed = fields.Field(column_name="Рама")

    class Meta:
        model = Artwork
        fields = ("id", "title", "technique", "year", "price", "for_sale", "framed")
        export_order = fields

    def dehydrate_technique(self, artwork):
        return artwork.technique.name

    def dehydrate_for_sale(self, artwork):
        return "В продаже" if artwork.for_sale else "Личная коллекция"

    def dehydrate_framed(self, artwork):
        return "В раме" if artwork.framed else "Без рамы"
