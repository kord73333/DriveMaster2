from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from shop.models import Car, Category, Service, ServiceRequest


class DomainWorkflowAndSearchTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="buyer",
            email="buyer@example.com",
            password="BuyerPassword123!",
        )
        self.client.force_login(self.user)

        self.sport_cat = Category.objects.create(name="Спортивные модели")
        self.suv_cat = Category.objects.create(name="Семейные внедорожники")

        self.porsche = Car.objects.create(
            category=self.sport_cat,
            brand="Porsche",
            name="911",
            year=2023,
            price="18500000.00",
            is_published=True,
        )
        self.ford = Car.objects.create(
            category=self.sport_cat,
            brand="Ford",
            name="GT",
            year=2022,
            price="55000000.00",
            is_published=True,
        )
        self.suv = Car.objects.create(
            category=self.suv_cat,
            brand="Grand",
            name="Family SUV",
            year=2024,
            price="2500000.00",
            is_published=True,
        )
        self.service = Service.objects.create(
            name="Техническое обслуживание (ТО)",
            price="5000.00",
        )

    def test_full_service_request_workflow_for_car_and_service(self):
        initial_count = ServiceRequest.objects.count()

        url_car = f"{reverse('request_new')}?car={self.porsche.pk}"
        resp_car = self.client.post(url_car, data={"message": "Хочу тест-драйв в пятницу"})
        self.assertEqual(resp_car.status_code, 302)
        self.assertEqual(resp_car["Location"], reverse("my_requests"))
        self.assertEqual(ServiceRequest.objects.count(), initial_count + 1)

        car_req = ServiceRequest.objects.first()
        self.assertEqual(car_req.user, self.user)
        self.assertEqual(car_req.car, self.porsche)
        self.assertIsNone(car_req.service)

        url_srv = f"{reverse('request_new')}?service={self.service.pk}"
        resp_srv = self.client.post(url_srv, data={"message": "Нужно пройти ТО"})
        self.assertEqual(resp_srv.status_code, 302)
        self.assertEqual(ServiceRequest.objects.count(), initial_count + 2)

        list_resp = self.client.get(reverse("my_requests"))
        self.assertContains(list_resp, "Хочу тест-драйв в пятницу")
        self.assertContains(list_resp, "Нужно пройти ТО")

    def test_catalog_search_and_category_filter(self):
        catalog_url = reverse("catalog")

        search_resp = self.client.get(catalog_url, {"q": "Porsche"})
        self.assertContains(search_resp, "Porsche 911")
        self.assertNotContains(search_resp, "Ford GT")
        self.assertNotContains(search_resp, "Grand Family SUV")

        cat_resp = self.client.get(catalog_url, {"category": str(self.suv_cat.pk)})
        self.assertContains(cat_resp, "Grand Family SUV")
        self.assertNotContains(cat_resp, "Porsche 911")