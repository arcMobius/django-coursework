"""Маршруты проекта."""

from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from gallery.views import ArtworkViewSet, InquiryViewSet

router = DefaultRouter()
router.register("artworks", ArtworkViewSet, basename="artwork")
router.register("inquiries", InquiryViewSet, basename="inquiry")

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/techniques/<int:technique_id>/artworks/",
        ArtworkViewSet.as_view({"get": "list"}),
        name="technique-artwork-list",
    ),
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
