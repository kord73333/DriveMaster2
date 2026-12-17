from django.contrib.auth.hashers import check_password, is_password_usable
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape

from shop.models import Car, Category, ServiceRequest


class SecurityTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Седаны")
        self.car = Car.objects.create(
            category=self.category,
            brand="Audi",
            name="A6",
            year=2023,
            price="6000000.00",
        )
        self.user = User.objects.create_user(
            username="sec_client",
            password="SecretUserPass123!",
        )

    def test_password_is_hashed_in_db(self):
        raw_pass = "SecretUserPass123!"
        self.user.refresh_from_db()
        self.assertNotEqual(self.user.password, raw_pass)
        self.assertTrue(is_password_usable(self.user.password))
        self.assertTrue(self.user.password.startswith("pbkdf2_"))
        self.assertTrue(check_password(raw_pass, self.user.password))

    def test_xss_in_catalog_search_and_request_comment_is_escaped(self):
        payload = "<script>alert('xss')</script>"
        resp = self.client.get(reverse("catalog"), {"q": payload})
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        self.assertNotIn(payload, html)
        self.assertIn(escape(payload), html)
        self.assertIn("Content-Security-Policy", resp.headers)

        self.client.force_login(self.user)
        self.client.post(
            f"{reverse('request_new')}?car={self.car.pk}",
            data={"message": payload},
        )
        my_resp = self.client.get(reverse("my_requests"))
        my_html = my_resp.content.decode("utf-8")
        self.assertNotIn(payload, my_html)
        self.assertIn(escape(payload), my_html)

    def test_sql_injection_payload_handled_safely(self):
        sqli = "' OR '1'='1'; DROP TABLE shop_car; --"
        resp = self.client.get(reverse("catalog"), {"q": sqli})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Car.objects.filter(pk=self.car.pk).exists())
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())