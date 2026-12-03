"""Заполняет БД контентом исходного сайта и создаёт администратора. Безопасно запускать повторно."""
import os
from datetime import datetime

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from shop.models import Car, Category, News, Service


def attach_image(obj, filename):
    """Копирует картинку из static/img в media (если файл существует и поле пустое)."""
    src = settings.BASE_DIR / "static" / "img" / filename
    if src.exists() and not obj.image:
        with open(src, "rb") as fh:
            obj.image.save(filename, File(fh), save=True)


class Command(BaseCommand):
    help = "Создаёт администратора и контент из исходных HTML-страниц"

    def handle(self, *args, **options):
        User = get_user_model()
        # --- администратор из переменных окружения ---
        username = os.environ.get("ADMIN_USERNAME", "admin")
        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username, os.environ.get("ADMIN_EMAIL", "admin@example.com"),
                                          os.environ.get("ADMIN_PASSWORD", "Admin12345!"))
            self.stdout.write(f"Создан администратор: {username}")
        admin_user = User.objects.get(username=username)
        Profile.objects.get_or_create(user=admin_user)

        # --- демо-пользователь ---
        demo, created = User.objects.get_or_create(username="user", defaults={"email": "user@example.com"})
        if created:
            demo.set_password("User12345!")  # пароль сохраняется в виде хеша
            demo.save()
        Profile.objects.get_or_create(user=demo, defaults={"phone": "+7 900 000-00-00"})

        # --- каталог (категории и тексты — из catalog.html; цены/названия моделей условные) ---
        sport, _ = Category.objects.get_or_create(name="Спортивные модели")
        family, _ = Category.objects.get_or_create(name="Семейные внедорожники")
        for cat, brand, name, year, price, img, desc in [
            (sport, "Ford", "GT", 2022, 55000000, "Ford_GT.jpg", "Высокая скорость и идеальная управляемость."),
            (sport, "Porsche", "911", 2023, 18500000, "porsh.avif", "Классика спорткаров: динамика и точность."),
            (family, "Grand", "Family SUV", 2024, 2500000, "grand.webp", "Безопасность и простор для всей семьи."),
        ]:
            car, _ = Car.objects.get_or_create(brand=brand, name=name, defaults={
                "category": cat, "year": year, "price": price, "description": desc})
            attach_image(car, img)

        # --- услуги (из service.html, в том же порядке; цены условные) ---
        for name, price in [("Компьютерная диагностика", 1500), ("Техническое обслуживание (ТО)", 5000),
                            ("Ремонт ходовой части", 4000), ("Шиномонтаж и балансировка", 2500)]:
            Service.objects.get_or_create(name=name, defaults={"price": price})

        # --- новости (из news.html, с исходными датами) ---
        for title, text, dt in [
            ("Весенняя диагностика бесплатно",
             "Приезжайте к нам до конца месяца и получите полную проверку авто в подарок.", datetime(2026, 3, 10, 12, 0)),
            ("Обновление модельного ряда", "Новые поступления уже в нашем шоу-руме.", datetime(2026, 3, 1, 12, 0)),
        ]:
            item, created = News.objects.get_or_create(title=title, defaults={"text": text, "author": admin_user})
            if created:
                # auto_now_add игнорирует переданное значение, поэтому выставляем дату через update()
                aware = timezone.make_aware(dt)
                News.objects.filter(pk=item.pk).update(created_at=aware, updated_at=aware)

        self.stdout.write(self.style.SUCCESS("Контент готов"))
