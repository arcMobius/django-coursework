"""Проверки сценария менеджера на демонстрационных данных."""

from decimal import Decimal
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from gallery.models import Artwork, Inquiry, Technique


class GalleryAdminTests(TestCase):
    """Сценарии менеджера на демонстрационных данных."""
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.manager = get_user_model().objects.get(username="manager")

    def test_manager_filters_catalog_and_reads_inquiry(self):
        """Менеджер находит работу и видит обращение."""
        self.assertFalse(self.manager.is_superuser)
        self.client.force_login(self.manager)
        listing = self.client.get(
            reverse("admin:gallery_artwork_changelist"),
            {"technique__id__exact": 2, "for_sale__exact": "1"},
        )
        self.assertEqual(listing.status_code, 200)
        self.assertEqual([row.pk for row in listing.context["cl"].result_list], [7])

        detail = self.client.get(reverse("admin:gallery_artwork_change", args=[7]))
        self.assertContains(detail, "Описание")
        self.assertContains(detail, "Продажа")
        self.assertContains(detail, "Можно посмотреть работу в субботу?")

    def test_seed_demo_preserves_existing_data(self):
        """Повторное наполнение сохраняет исходные записи."""
        call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Technique.objects.count(), 3)
        self.assertEqual(Artwork.objects.count(), 11)
        self.assertEqual(Inquiry.objects.get(pk=1).owner.username, "boris")
        coast = Artwork.objects.get(pk=7)
        prices = coast.history.order_by("history_date", "history_id").values_list(
            "price", flat=True
        )
        self.assertEqual(list(prices), [Decimal("42000.00"), Decimal("48000.00")])
