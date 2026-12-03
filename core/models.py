"""Абстрактная базовая модель с полями времени создания/обновления."""
from django.db import models


class TimeStampedModel(models.Model):
    """Общие поля для всех моделей проекта. В БД собственной таблицы не создаёт (abstract)."""
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)  # ставится один раз при создании
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)    # обновляется при каждом save()

    class Meta:
        abstract = True
