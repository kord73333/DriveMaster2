"""Добавляем ссылку на выгрузку отчёта на главную страницу админки."""
from django.contrib import admin

admin.site.index_template = "admin/dm_index.html"
