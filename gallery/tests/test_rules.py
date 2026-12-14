"""Проверки года, цены и прав на создание работ."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from gallery.models import Artwork, Technique


class ArtworkRulesTests(APITestCase):
    """Проверки года, цены и прав на создание работы."""
    @classmethod
    def setUpTestData(cls):
        cls.technique = Technique.objects.create(name="Акварель")
        cls.manager = get_user_model().objects.create_user(username="manager", is_staff=True)
        cls.manager.user_permissions.add(Permission.objects.get(
            content_type__app_label="gallery", codename="add_artwork"
        ))

    def payload(self, **overrides):
        """Готовит допустимый запрос с заменяемыми полями."""
        data = {
            "title": "Берег",
            "technique": self.technique.pk,
            "year": timezone.localdate().year,
            "for_sale": True,
            "price": "0.01",
        }
        data.update(overrides)
        return data

    def assert_rejection_preserves_database(self, field, **invalid):
        """Сравнивает записи до и после отклонения запроса."""
        self.client.force_login(self.manager)
        url = reverse("artwork-list")
        accepted = self.client.post(url, self.payload(), format="json")
        self.assertEqual(accepted.status_code, 201, accepted.data)
        before = list(Artwork.objects.order_by("pk").values())

        rejected = self.client.post(url, self.payload(**invalid), format="json")
        self.assertEqual(rejected.status_code, 400, rejected.data)
        self.assertIn(field, rejected.data)
        self.assertEqual(len(before), 1)
        self.assertEqual(list(Artwork.objects.order_by("pk").values()), before)

    def test_future_year(self):
        """Следующий год отклоняется."""
        self.assert_rejection_preserves_database("year", year=timezone.localdate().year + 1)

    def test_zero_price(self):
        """Для работы в продаже нулевая цена отклоняется."""
        self.assert_rejection_preserves_database("price", price="0.00")

    def test_only_staff_with_permission_can_create_artwork(self):
        """Создание требует права сотрудника."""
        url = reverse("artwork-list")
        self.assertEqual(self.client.post(url, self.payload(), format="json").status_code, 403)

        staff = get_user_model().objects.create_user(username="staff", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.post(url, self.payload(), format="json").status_code, 403)
        self.assertFalse(Artwork.objects.exists())

    def test_model_validation_used_by_admin_form(self):
        """Модель проверяет год и цену при полной валидации."""
        work = Artwork(
            title="Берег", technique=self.technique,
            year=timezone.localdate().year + 1, for_sale=True, price=0,
        )
        with self.assertRaises(ValidationError) as error:
            work.full_clean()
        self.assertIn("year", error.exception.message_dict)
        self.assertIn("price", error.exception.message_dict)
