from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Profile(TimeStampedModel):
    """Дополнительные данные пользователя (связь один-к-одному с auth_user)."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, verbose_name="Пользователь",
                                on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField("Телефон", max_length=20, blank=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return f"Профиль {self.user}"
