"""Модели предметной области. Все наследуются от TimeStampedModel (created_at / updated_at)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from core.models import TimeStampedModel


class Category(TimeStampedModel):
    """Категория автомобилей (седан, купе, внедорожник...)."""
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Car(TimeStampedModel):
    """Автомобиль в каталоге. Связь: много автомобилей -> одна категория."""
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT, related_name="cars")
    brand = models.CharField("Марка", max_length=100)
    name = models.CharField("Модель", max_length=150)
    year = models.PositiveSmallIntegerField("Год выпуска", default=2024)
    price = models.DecimalField("Цена, ₽", max_digits=12, decimal_places=2)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Фото", upload_to="cars/", blank=True)
    is_published = models.BooleanField("Опубликовано", default=True)

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.brand} {self.name}"


class Service(TimeStampedModel):
    """Услуга автосервиса."""
    name = models.CharField("Название", max_length=150)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена от, ₽", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        ordering = ["pk"]  # порядок добавления

    def __str__(self):
        return self.name


class News(TimeStampedModel):
    """Новость. Автор — пользователь (связь с таблицей auth_user)."""
    title = models.CharField("Заголовок", max_length=200)
    text = models.TextField("Текст")
    image = models.ImageField("Картинка", upload_to="news/", blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Автор", null=True, blank=True,
                               on_delete=models.SET_NULL, related_name="news")
    is_published = models.BooleanField("Опубликовано", default=True)

    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ServiceRequest(TimeStampedModel):
    """Заявка зарегистрированного пользователя на тест-драйв (car) или услугу (service)."""

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_WORK = "in_work", "В работе"
        DONE = "done", "Выполнена"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Пользователь",
                             on_delete=models.CASCADE, related_name="requests")
    car = models.ForeignKey(Car, verbose_name="Автомобиль", null=True, blank=True,
                            on_delete=models.SET_NULL, related_name="requests")
    service = models.ForeignKey(Service, verbose_name="Услуга", null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="requests")
    message = models.TextField("Комментарий", max_length=1000)
    status = models.CharField("Статус", max_length=10, choices=Status.choices, default=Status.NEW)

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заявка #{self.pk} от {self.user}"

    def clean(self):
        # Заявка должна относиться либо к автомобилю, либо к услуге
        if not self.car and not self.service:
            raise ValidationError("Укажите автомобиль или услугу.")
