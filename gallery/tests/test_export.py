"""Проверка содержимого XLSX, скачанного из админки."""

from io import BytesIO

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from gallery.models import Artwork, Technique


class ArtworkExportTests(TestCase):
    """Проверки содержимого книг, скачанных из админки."""
    headers = ("ID", "Работа", "Техника", "Год", "Цена, руб.", "Статус", "Рама")

    @classmethod
    def setUpTestData(cls):
        cls.manager = get_user_model().objects.create_superuser(username="export_admin")
        watercolor = Technique.objects.create(name="Акварель")
        cls.artwork = Artwork.objects.create(
            title="Северный берег",
            technique=watercolor,
            year=2025,
            price="48000.00",
            for_sale=True,
            framed=True,
        )
        Artwork.objects.create(title="Летний пейзаж", technique=watercolor, year=2024)

    def download_rows(self, search):
        """Скачивает XLSX и возвращает строки первой вкладки."""
        self.client.force_login(self.manager)
        response = self.client.get(reverse("admin:gallery_artwork_export"), {"q": search})
        self.assertEqual(response.status_code, 200)
        self.assertIn(".xlsx", response.headers["Content-Disposition"])

        workbook = load_workbook(BytesIO(response.content), read_only=True, data_only=True)
        try:
            return list(workbook.active.values)
        finally:
            workbook.close()

    def test_xlsx_matches_catalog_search(self):
        """В файл попадают только результаты поиска."""
        rows = self.download_rows("Северный")
        self.assertEqual(rows, [
            self.headers,
            (self.artwork.pk, "Северный берег", "Акварель", 2025, 48000, "В продаже", "В раме"),
        ])

    def test_empty_xlsx_preserves_headers(self):
        """Пустая выгрузка содержит заголовки колонок."""
        self.assertEqual(self.download_rows("zzz404"), [self.headers])
