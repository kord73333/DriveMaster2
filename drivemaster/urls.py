"""Корневая маршрутизация."""
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from django.conf import settings

from reports.views import report_export

urlpatterns = [
    # Страница выгрузки xlsx должна идти ДО admin.site.urls, иначе её перехватит админка
    path("admin/reports/export/", report_export, name="report_export"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("", include("shop.urls")),
    # Загруженные картинки (media) отдаём напрямую — достаточно для учебного проекта в Docker
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
