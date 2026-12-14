"""Проверка подборок на исходных демонстрационных данных."""

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from gallery.queries import exhibition, unframed


class GalleryQueryTests(TestCase):
    """Проверки двух подборок из демонстрационного каталога."""
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def test_exhibition_excludes_works_outside_sale(self):
        """Работа из коллекции не попадает в подборку."""
        self.assertEqual(list(exhibition(2).values_list("pk", flat=True)), [7])

    def test_unframed_accepts_either_price_or_year(self):
        """Для отбора достаточно подходящей цены или года."""
        self.assertEqual(list(unframed().values_list("pk", flat=True)), [1, 5, 6, 11])
