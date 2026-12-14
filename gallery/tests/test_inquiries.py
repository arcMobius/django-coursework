"""Проверки создания и просмотра запросов о покупке."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from gallery.models import Artwork, Inquiry, Technique


class InquiryTests(APITestCase):
    """Проверки создания и доступа к личным обращениям."""
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.anna = users.create_user(username="anna")
        cls.boris = users.create_user(username="boris")
        technique = Technique.objects.create(name="Акварель")
        cls.on_sale = Artwork.objects.create(
            title="Северный берег",
            technique=technique,
            year=2025,
            for_sale=True,
            price="48000.00",
        )
        cls.collection = Artwork.objects.create(
            title="Летний пейзаж",
            technique=technique,
            year=2024,
            for_sale=False,
        )

    def post_inquiry(self, artwork):
        """Отправляет запрос о покупке выбранной работы."""
        return self.client.post(
            reverse("inquiry-list"),
            {"artwork": artwork.pk, "message": "Уточните условия покупки"},
            format="json",
        )

    def test_create_inquiry_for_sale_artwork(self):
        """После входа обращение получает владельца."""
        self.client.force_login(self.anna)

        response = self.post_inquiry(self.on_sale)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Inquiry.objects.count(), 1)
        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.owner_id, self.anna.pk)
        self.assertEqual(inquiry.artwork_id, self.on_sale.pk)
        self.assertEqual(response.data["id"], inquiry.pk)

    def test_collection_remains_visible(self):
        """Коллекция видна гостю, запрос о покупке отклоняется."""
        catalog = self.client.get(
            reverse("artwork-list"), {"technique": self.on_sale.technique_id}
        )
        self.assertEqual(catalog.status_code, status.HTTP_200_OK)
        self.assertCountEqual(
            [item["id"] for item in catalog.data["results"]],
            [self.on_sale.pk, self.collection.pk],
        )

        for artwork in (self.on_sale, self.collection):
            response = self.client.get(reverse("artwork-detail", args=[artwork.pk]))
            self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.client.force_login(self.anna)
        accepted = self.post_inquiry(self.on_sale)
        self.assertEqual(accepted.status_code, status.HTTP_201_CREATED)
        before = list(Inquiry.objects.order_by("pk").values())

        rejected = self.post_inquiry(self.collection)

        self.assertEqual(rejected.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("artwork", rejected.data)
        self.assertEqual(list(Inquiry.objects.order_by("pk").values()), before)
        self.assertEqual(Inquiry.objects.get().artwork_id, self.on_sale.pk)

    def test_guest_cannot_create_inquiry(self):
        """Гость получает отказ, записи остаются прежними."""
        Inquiry.objects.create(
            owner=self.boris, artwork=self.on_sale, message="Есть ли доставка?"
        )
        before = list(Inquiry.objects.order_by("pk").values())

        response = self.post_inquiry(self.on_sale)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(list(Inquiry.objects.order_by("pk").values()), before)

    def test_list_contains_only_own_inquiries(self):
        """Покупатель видит только свои обращения."""
        own = Inquiry.objects.create(
            owner=self.anna, artwork=self.on_sale, message="Цена с рамой?"
        )
        Inquiry.objects.create(
            owner=self.boris, artwork=self.on_sale, message="Есть ли доставка?"
        )
        self.client.force_login(self.anna)

        response = self.client.get(reverse("inquiry-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["id"] for row in response.data], [own.pk])
        self.assertEqual(Inquiry.objects.count(), 2)

    def test_both_routes_require_login_and_share_validation(self):
        """Оба маршрута проверяют вход и продажу."""
        list_url = reverse("inquiry-list")
        sale_url = reverse("artwork-create-inquiries", args=[self.on_sale.pk])
        collection_url = reverse("artwork-create-inquiries", args=[self.collection.pk])
        message = {"message": "Цена с рамой?"}

        valid_requests = (
            (list_url, {**message, "artwork": self.on_sale.pk}),
            (sale_url, message),
        )
        for url, data in valid_requests:
            response = self.client.post(url, data, format="json")
            self.assertEqual(response.status_code, 403, response.data)
        self.assertFalse(Inquiry.objects.exists())

        self.client.force_login(self.anna)
        for url, data in valid_requests:
            response = self.client.post(url, data, format="json")
            self.assertEqual(response.status_code, 201, response.data)
            saved = Inquiry.objects.get(pk=response.data["id"])
            self.assertEqual(saved.owner_id, self.anna.pk)
            self.assertEqual(saved.artwork_id, self.on_sale.pk)

        before = list(Inquiry.objects.order_by("pk").values())
        self.assertEqual(len(before), 2)
        errors = []
        for url, data in (
            (list_url, {**message, "artwork": self.collection.pk}),
            (collection_url, message),
        ):
            response = self.client.post(url, data, format="json")
            self.assertEqual(response.status_code, 400, response.data)
            errors.append(response.data["artwork"])
            self.assertEqual(list(Inquiry.objects.order_by("pk").values()), before)
        self.assertEqual(errors[0], errors[1])

    def test_action_uses_artwork_from_url_and_owner_from_session(self):
        """Адрес и сессия определяют связи."""
        self.client.force_login(self.anna)
        url = reverse("artwork-create-inquiries", args=[self.on_sale.pk])
        response = self.client.post(
            url,
            {"message": "Цена с рамой?", "artwork": self.collection.pk, "owner": self.boris.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.artwork_id, self.on_sale.pk)
        self.assertEqual(inquiry.owner_id, self.anna.pk)
