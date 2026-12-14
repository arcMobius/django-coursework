"""Административная панель галереи."""

from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork


@admin.register(Artwork)
class ArtworkAdmin(SimpleHistoryAdmin):
    pass
