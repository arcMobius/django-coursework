"""Демонстрационные данные для запуска и защиты."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand
from django.db import transaction

from gallery.models import Artwork, Inquiry, Technique


# Название, техника, год, начальная цена, статус продажи, наличие рамы.
DEMO_ARTWORKS = (
    ("Весенний сад", 1, 2025, 35000, True, False),
    ("Утро в мастерской", 1, 2021, 65000, True, False),
    ("Зимний пейзаж", 3, 2023, 45000, True, True),
    ("Городской пейзаж", 3, 2025, 0, False, False),
    ("Сад в июле", 1, 2025, 72000, True, False),
    ("Лодки у причала", 3, 2020, 17000, True, False),
    ("Северный берег", 2, 2022, 42000, True, True),
    ("Летний пейзаж", 2, 2025, 0, False, True),
    ("Тихая гавань", 1, 2024, 61000, True, True),
    ("Этюд", 3, 2019, 0, False, True),
    ("Этюд", 1, 2025, 24000, True, False),
)

MANAGER_PERMISSIONS = (
    "add_artwork", "change_artwork", "view_artwork",
    "add_technique", "change_technique", "view_technique",
    "view_inquiry",
)


def create_demo_artworks():
    """Создать работы и записать изменение цены «Северного берега»."""
    for pk, row in enumerate(DEMO_ARTWORKS, start=1):
        title, technique_id, year, price, for_sale, framed = row
        Artwork.objects.create(
            pk=pk, title=title, technique_id=technique_id, year=year,
            price=price, for_sale=for_sale, framed=framed,
        )

    coast = Artwork.objects.get(pk=7)
    coast.price = 48000
    coast.save(update_fields=["price"])


class Command(BaseCommand):
    """Наполняет пустую галерею данными для демонстрации."""
    help = "Добавить демонстрационные данные в пустую галерею."

    @transaction.atomic
    def handle(self, *args, **options):
        users = get_user_model().objects
        if (
            Technique.objects.exists()
            or Artwork.objects.exists()
            or Inquiry.objects.exists()
            or users.filter(username__in=("anna", "boris", "manager")).exists()
        ):
            self.stdout.write(
                "Наполнение пропущено: данные галереи или демо-пользователи уже есть."
            )
            return

        for pk, name in enumerate(("Масло", "Акварель", "Пастель"), start=1):
            Technique.objects.create(pk=pk, name=name)

        create_demo_artworks()

        users.create_user(username="anna", password="Anna-demo-09")
        boris = users.create_user(username="boris", password="Boris-demo-09")
        manager = users.create_user(
            username="manager", password="Manager-demo-09", is_staff=True
        )
        manager.user_permissions.set(Permission.objects.filter(
            content_type__app_label="gallery", codename__in=MANAGER_PERMISSIONS
        ))
        Inquiry.objects.create(
            pk=1, artwork_id=7, owner=boris, message="Можно посмотреть работу в субботу?"
        )
        self.stdout.write(self.style.SUCCESS(
            "Созданы 3 техники, 11 работ, 3 демо-пользователя и 1 обращение."
        ))
