"""Модели каталога и обращений покупателей."""

from decimal import Decimal

from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from simple_history.models import HistoricalRecords

from .validators import validate_sale_price, validate_year


class Technique(models.Model):
    """Техника, в которой выполнена работа."""

    name = models.CharField("Название", max_length=100, unique=True)

    def __str__(self):
        return self.name


class Artwork(models.Model):
    """Работа на продажу или из личной коллекции."""

    title = models.CharField("Название", max_length=200)
    technique = models.ForeignKey(
        Technique, on_delete=models.PROTECT, related_name="artworks"
    )
    for_sale = models.BooleanField("В продаже", default=False)
    year = models.PositiveSmallIntegerField("Год создания", validators=[validate_year])
    price = models.DecimalField(
        "Цена", max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    framed = models.BooleanField("В раме", default=False)
    history = HistoricalRecords()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(for_sale=False) | models.Q(price__gt=0),
                name="valid_artwork_price",
            )
        ]

    def clean(self):
        super().clean()
        try:
            validate_sale_price(self.for_sale, self.price)
        except ValidationError as exc:
            raise ValidationError({"price": exc.messages}) from exc

    def __str__(self):
        return f"{self.title} ({self.year}, № {self.pk})"


class Inquiry(models.Model):
    """Запрос пользователя о покупке конкретной работы."""

    artwork = models.ForeignKey(
        Artwork, on_delete=models.PROTECT, related_name="inquiries"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="purchase_inquiries",
    )
    message = models.TextField("Сообщение")

    class Meta:
        ordering = ["-pk"]

    def __str__(self):
        return f"Обращение № {self.pk} по работе «{self.artwork.title}»"
