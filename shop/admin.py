"""Регистрация моделей в административной панели."""
from django.contrib import admin

from .models import Car, Category, News, Service, ServiceRequest

COMMON_RO = ("created_at", "updated_at")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at", "updated_at")
    readonly_fields = COMMON_RO


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("brand", "name", "category", "year", "price", "is_published", "updated_at")
    list_filter = ("category", "is_published")
    search_fields = ("brand", "name")
    readonly_fields = COMMON_RO


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "updated_at")
    search_fields = ("name",)
    readonly_fields = COMMON_RO


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "is_published", "created_at", "updated_at")
    list_filter = ("is_published",)
    search_fields = ("title",)
    readonly_fields = COMMON_RO


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "car", "service", "status", "created_at")
    list_filter = ("status",)
    list_editable = ("status",)
    readonly_fields = COMMON_RO
