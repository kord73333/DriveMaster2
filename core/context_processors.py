"""Контекст-процессор: дата и время последнего обновления контента сайта."""
from django.db.models import Max

from shop.models import Car, News, Service


def content_updated(request):
    """Берёт самое позднее updated_at среди контентных таблиц (авто, услуги, новости)."""
    dates = [
        model.objects.aggregate(m=Max("updated_at"))["m"]
        for model in (Car, Service, News)
    ]
    dates = [d for d in dates if d]
    return {"content_updated": max(dates) if dates else None}
