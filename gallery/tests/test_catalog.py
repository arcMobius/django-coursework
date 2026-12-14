"""Проверки публичного каталога."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from gallery.models import Artwork, Technique


class CatalogTests(APITestCase):
    """Проверки публичного каталога через API."""
    @classmethod
    def setUpTestData(cls):
        cls.watercolor = Technique.objects.create(name="Акварель")
        oil = Technique.objects.create(name="Масло")
        cls.first = Artwork.objects.create(
            title="Этюд", technique=cls.watercolor, year=2025,
            price="48000.00", for_sale=True, framed=True,
        )
        cls.second = Artwork.objects.create(
            title="Этюд", technique=cls.watercolor, year=2024,
        )
        cls.landscape = Artwork.objects.create(
            title="Зимний пейзаж", technique=oil, year=2023,
            price="51000.00", for_sale=True,
        )
        Artwork.objects.bulk_create([
            Artwork(
                title=f"Работа {number}", technique=oil, year=2020,
                price="90000.00", for_sale=True,
            )
            for number in range(8)
        ])

    def get_catalog(self, **params):
        """Получает страницу каталога с заданными параметрами."""
        response = self.client.get(reverse("artwork-list"), params)
        self.assertEqual(response.status_code, 200, response.data)
        return response.data

    def test_pagination(self):
        """Одинаковые названия не нарушают порядок страниц."""
        first_page = self.get_catalog()
        second_page = self.get_catalog(page=2)
        first_ids = [item["id"] for item in first_page["results"]]
        second_ids = [item["id"] for item in second_page["results"]]

        self.assertEqual(first_page["count"], 11)
        self.assertEqual(len(first_ids), 10)
        self.assertEqual(len(second_ids), 1)
        self.assertEqual(len(set(first_ids + second_ids)), 11)
        self.assertEqual(first_ids[-1], self.first.pk)
        self.assertEqual(second_ids, [self.second.pk])

    def test_filters(self):
        """Проверяет пять фильтров, их комбинацию и пустой ответ."""
        cases = (
            ({"technique": self.watercolor.pk}, [self.first.pk, self.second.pk]),
            ({"year": 2025}, [self.first.pk]),
            ({"price_max": 48000}, [self.first.pk, self.second.pk]),
            ({"framed": "true"}, [self.first.pk]),
            ({"for_sale": "false"}, [self.second.pk]),
            ({"technique": self.watercolor.pk, "for_sale": "true"}, [self.first.pk]),
            ({"year": 1900}, []),
        )
        for params, expected in cases:
            with self.subTest(params=params):
                page = self.get_catalog(**params)
                self.assertEqual(page["count"], len(expected))
                self.assertCountEqual([row["id"] for row in page["results"]], expected)

    def test_title_fragment(self):
        """Поиск находит работу по фрагменту названия."""
        page = self.get_catalog(search="пейзаж")
        self.assertEqual([row["id"] for row in page["results"]], [self.landscape.pk])

    def test_sale_selection(self):
        """Подборка отбирает продаваемые работы и сохраняет поиск."""
        url = reverse("artwork-for-sale")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        page = response.data
        ids = [row["id"] for row in page["results"]]
        self.assertEqual(page["count"], 10)
        self.assertIn(self.first.pk, ids)
        self.assertNotIn(self.second.pk, ids)
        self.assertTrue(all(row["for_sale"] for row in page["results"]))

        filtered = self.client.get(url, {"search": "пейзаж"})
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(
            [row["id"] for row in filtered.data["results"]],
            [self.landscape.pk],
        )

    def test_price_history(self):
        """Обе цены сохраняются, история доступна в админке."""
        artwork = Artwork.objects.create(
            title="Берег", technique=self.watercolor, year=2025,
            for_sale=True, price=Decimal("42000.00"),
        )
        artwork.price = Decimal("48000.00")
        artwork.save(update_fields=["price"])

        prices = artwork.history.order_by("history_date", "history_id").values_list(
            "price", flat=True
        )
        self.assertEqual(list(prices), [Decimal("42000.00"), Decimal("48000.00")])

        admin_user = get_user_model().objects.create_superuser(username="history_admin")
        self.client.force_login(admin_user)
        url = reverse("admin:gallery_artwork_history", args=[artwork.pk])
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_technique_path(self):
        """Каталог с техникой в URL возвращает только работы этой техники."""
        url = reverse("technique-artwork-list", kwargs={"technique_id": self.watercolor.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(
            [row["id"] for row in response.data["results"]],
            [self.first.pk, self.second.pk],
        )

    def test_min_year_parameter(self):
        """Граница года включается, неверное значение даёт 400."""
        page = self.get_catalog(min_year=2025)
        self.assertEqual([row["id"] for row in page["results"]], [self.first.pk])
        self.assertEqual(self.get_catalog(min_year=9999)["results"], [])

        for value in ("abc", "0", "10000", ""):
            with self.subTest(value=value):
                invalid = self.client.get(reverse("artwork-list"), {"min_year": value})
                self.assertEqual(invalid.status_code, 400)
                self.assertIn("min_year", invalid.data)
