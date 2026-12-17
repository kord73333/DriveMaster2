from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from shop.models import Car, Category, News, Service, ServiceRequest


class ViewsAndAuthTests(TestCase):
    def setUp(self):
        self.anon = Client()
        self.user_client = Client()
        self.admin_client = Client()

        self.user = User.objects.create_user(
            username="client_user",
            email="client@example.com",
            password="ClientPassword123!",
        )
        self.admin = User.objects.create_superuser(
            username="admin_user",
            email="admin@example.com",
            password="AdminPassword123!",
        )

        self.user_client.force_login(self.user)
        self.admin_client.force_login(self.admin)

        self.category = Category.objects.create(name="Внедорожники")
        self.car = Car.objects.create(
            category=self.category,
            brand="Grand",
            name="Family SUV",
            year=2024,
            price="2500000.00",
            is_published=True,
        )
        self.service = Service.objects.create(name="Замена масла", price="3000.00")
        self.news = News.objects.create(
            title="Открытие сезона",
            text="Текст новости",
            author=self.admin,
            is_published=True,
        )

    def test_public_pages_return_200_and_missing_returns_404(self):
        public_urls = [
            reverse("home"),
            reverse("catalog"),
            reverse("car_detail", kwargs={"pk": self.car.pk}),
            reverse("services"),
            reverse("news_list"),
            reverse("news_detail", kwargs={"pk": self.news.pk}),
            reverse("contacts"),
            reverse("login"),
            reverse("register"),
        ]
        for url in public_urls:
            resp = self.anon.get(url)
            self.assertEqual(resp.status_code, 200, f"Ожидался 200 для {url}, получен {resp.status_code}")

        self.assertEqual(self.anon.get(reverse("car_detail", kwargs={"pk": 99999})).status_code, 404)
        self.assertEqual(self.anon.get(reverse("news_detail", kwargs={"pk": 99999})).status_code, 404)

    def test_guest_redirected_from_protected_pages(self):
        my_req_url = reverse("my_requests")
        new_req_url = f"{reverse('request_new')}?car={self.car.pk}"

        resp_my = self.anon.get(my_req_url)
        self.assertEqual(resp_my.status_code, 302)
        self.assertIn(reverse("login"), resp_my["Location"])

        resp_new = self.anon.get(new_req_url)
        self.assertEqual(resp_new.status_code, 302)
        self.assertIn(reverse("login"), resp_new["Location"])

    def test_user_and_admin_access_permissions(self):
        # Обычный пользователь имеет доступ к своим заявкам, но не к админке и отчётам
        self.assertEqual(self.user_client.get(reverse("my_requests")).status_code, 200)

        admin_resp = self.user_client.get(reverse("admin:index"))
        self.assertEqual(admin_resp.status_code, 302)
        self.assertIn(reverse("admin:login"), admin_resp["Location"])

        report_resp = self.user_client.get(reverse("report_export"))
        self.assertEqual(report_resp.status_code, 302)
        self.assertIn(reverse("admin:login"), report_resp["Location"])

        # Администратор имеет доступ к админке и странице выгрузки
        self.assertEqual(self.admin_client.get(reverse("admin:index")).status_code, 200)
        self.assertEqual(self.admin_client.get(reverse("report_export")).status_code, 200)

    def test_login_and_logout_redirects(self):
        login_client = Client()
        resp = login_client.post(
            reverse("login"),
            data={"username": "client_user", "password": "ClientPassword123!"},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], reverse("home"))

        logout_resp = login_client.post(reverse("logout"))
        self.assertEqual(logout_resp.status_code, 302)
        self.assertEqual(logout_resp["Location"], reverse("home"))

    def test_user_sees_only_own_requests(self):
        other_user = User.objects.create_user(username="other", password="OtherPassword123!")
        own_req = ServiceRequest.objects.create(
            user=self.user, car=self.car, message="Моя заявка"
        )
        foreign_req = ServiceRequest.objects.create(
            user=other_user, service=self.service, message="Чужая заявка"
        )

        resp = self.user_client.get(reverse("my_requests"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, own_req.message)
        self.assertNotContains(resp, foreign_req.message)