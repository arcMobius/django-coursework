"""Колонки выгрузки каталога в Excel."""

from import_export import fields, resources, widgets

from .models import Artwork


class ArtworkResource(resources.ModelResource):
    """Преобразует работы в строки выгрузки XLSX."""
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
        """Задаёт состав и порядок колонок."""
        model = Artwork
        fields = ("id", "title", "technique", "year", "price", "for_sale", "framed")
        export_order = fields

    def dehydrate_technique(self, artwork):
        """Выводит название техники."""
        return artwork.technique.name

    def dehydrate_for_sale(self, artwork):
        """Подписывает статус продажи."""
        return "В продаже" if artwork.for_sale else "Личная коллекция"

    def dehydrate_framed(self, artwork):
        """Подписывает наличие рамы."""
        return "В раме" if artwork.framed else "Без рамы"
