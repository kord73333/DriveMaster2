from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.models import Profile
from shop.models import Car, Category, News, Service, ServiceRequest


class ModelsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="driver_test",
            email="driver@example.com",
            password="StrongPassword123!",
        )
        self.category = Category.objects.create(name="Спортивные модели")
        self.car = Car.objects.create(
            category=self.category,
            brand="Porsche",
            name="911",
            year=2023,
            price="18500000.00",
            description="Тестовое описание авто",
        )
        self.service = Service.objects.create(
            name="Компьютерная диагностика",
            description="Проверка систем авто",
            price="1500.00",
        )

    def test_models_creation_and_relations(self):
        profile = Profile.objects.create(user=self.user, phone="+7 900 111-22-33")
        news = News.objects.create(
            title="Новая акция",
            text="Подробности акции",
            author=self.user,
        )
        req = ServiceRequest.objects.create(
            user=self.user,
            car=self.car,
            message="Хочу записаться на тест-драйв",
        )

        self.assertEqual(profile.user, self.user)
        self.assertEqual(self.user.profile, profile)
        self.assertEqual(self.car.category, self.category)
        self.assertIn(self.car, self.category.cars.all())
        self.assertEqual(news.author, self.user)
        self.assertIn(news, self.user.news.all())
        self.assertEqual(req.user, self.user)
        self.assertEqual(req.car, self.car)
        self.assertEqual(req.status, ServiceRequest.Status.NEW)

    def test_timestamps_auto_set_and_updated(self):
        car = self.car
        self.assertIsNotNone(car.created_at)
        self.assertIsNotNone(car.updated_at)

        original_created = car.created_at
        past_time = car.updated_at - timedelta(hours=2)
        Car.objects.filter(pk=car.pk).update(updated_at=past_time)
        car.refresh_from_db()

        car.price = "19000000.00"
        car.save()
        car.refresh_from_db()

        self.assertEqual(car.created_at, original_created)
        self.assertGreater(car.updated_at, past_time)

    def test_category_uniqueness_and_service_request_clean(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(name="Спортивные модели")

        invalid_req = ServiceRequest(
            user=self.user,
            car=None,
            service=None,
            message="Заявка без авто и без услуги",
        )
        with self.assertRaises(ValidationError):
            invalid_req.full_clean()