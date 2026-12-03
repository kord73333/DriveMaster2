"""Реестр таблиц и полей, доступных для выгрузки. Работает как белый список для защиты ввода."""
from django.contrib.auth.models import User

from accounts.models import Profile
from shop.models import Car, Category, News, Service, ServiceRequest

MODELS = [User, Profile, Category, Car, Service, News, ServiceRequest]
HIDDEN_FIELDS = {"password"}  # хеш пароля никогда не выгружаем


def table_key(model):
    return model._meta.label_lower          # например "shop.car"


def get_fields(model):
    """Список (имя_атрибута, подпись) для всех столбцов таблицы, кроме скрытых."""
    return [(f.attname, str(f.verbose_name).capitalize())
            for f in model._meta.concrete_fields if f.name not in HIDDEN_FIELDS]


def get_registry():
    """{ключ: {model, label, fields}} для шаблона и валидации."""
    return {
        table_key(m): {"key": table_key(m), "model": m,
                       "label": str(m._meta.verbose_name_plural).capitalize(),
                       "table": m._meta.db_table,
                       "fields": [{"name": n, "label": l} for n, l in get_fields(m)]}
        for m in MODELS
    }
