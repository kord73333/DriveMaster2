from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.test import TestCase

from accounts.forms import RegisterForm
from accounts.models import Profile
from shop.forms import RequestForm
from shop.models import Car, Category, ServiceRequest


class FormsTests(TestCase):
    def setUp(self):
        self.password = "ValidPass123!"
        self.existing_user = User.objects.create_user(
            username="existing_user",
            email="existing@example.com",
            password=self.password,
        )
        self.category = Category.objects.create(name="Седаны")
        self.car = Car.objects.create(
            category=self.category,
            brand="Toyota",
            name="Camry",
            year=2024,
            price="3500000.00",
        )

    def test_register_form_valid_creates_user_and_profile(self):
        form = RegisterForm(
            data={
                "username": "new_driver",
                "email": "NewDriver@Example.com",
                "phone": "+7 (999) 123-45-67",
                "password1": "SafePassword2026!",
                "password2": "SafePassword2026!",
            }
        )
        self.assertTrue(form.is_valid(), form.errors.as_text())
        user = form.save()
        self.assertEqual(user.email, "newdriver@example.com")
        self.assertTrue(Profile.objects.filter(user=user, phone="+7 (999) 123-45-67").exists())

    def test_register_form_invalid_duplicate_email_and_bad_phone(self):
        form = RegisterForm(
            data={
                "username": "another_user",
                "email": "existing@example.com",
                "phone": "abc_not_phone",
                "password1": "SafePassword2026!",
                "password2": "SafePassword2026!",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)
        self.assertIn("phone", form.errors)

    def test_login_form_valid_and_invalid(self):
        valid = AuthenticationForm(
            request=None,
            data={"username": "existing_user", "password": self.password},
        )
        self.assertTrue(valid.is_valid())

        invalid = AuthenticationForm(
            request=None,
            data={"username": "existing_user", "password": "WrongPassword!"},
        )
        self.assertFalse(invalid.is_valid())

    def test_request_form_valid_and_invalid_empty_message(self):
        valid_instance = ServiceRequest(user=self.existing_user, car=self.car)
        valid_form = RequestForm(
            data={"message": "Удобно в субботу после 14:00"},
            instance=valid_instance,
        )
        self.assertTrue(valid_form.is_valid(), valid_form.errors.as_text())

        invalid_instance = ServiceRequest(user=self.existing_user, car=self.car)
        invalid_form = RequestForm(data={"message": ""}, instance=invalid_instance)
        self.assertFalse(invalid_form.is_valid())
        self.assertIn("message", invalid_form.errors)