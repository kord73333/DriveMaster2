from io import BytesIO

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from openpyxl import load_workbook

from shop.models import Car, Category


class AdminXlsxExportTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin_xlsx",
            email="admin@example.com",
            password="AdminPassword123!",
        )
        self.client.force_login(self.admin)

        self.cat = Category.objects.create(name="=SUM(1,1)")
        self.car = Car.objects.create(
            category=self.cat,
            brand="BMW",
            name="M5",
            year=2024,
            price="12000000.00",
            description="Скрытое по выбору описание",
        )

    def test_export_selected_tables_and_columns_excludes_password(self):
        url = reverse("report_export")
        response = self.client.post(
            url,
            data={
                "tables": ["shop.car", "auth.user"],
                "fields__shop.car": ["brand", "name", "price"],
                "fields__auth.user": ["username", "password"],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertIn(".xlsx", response["Content-Disposition"])

        wb = load_workbook(filename=BytesIO(response.content))
        self.assertEqual(len(wb.sheetnames), 2)

        ws_cars = wb["Автомобили"]
        car_headers = [cell.value for cell in ws_cars[1]]
        self.assertEqual(car_headers, ["Марка", "Модель", "Цена, ₽"])
        car_rows = [[cell.value for cell in row] for row in ws_cars.iter_rows(min_row=2)]
        self.assertEqual(len(car_rows), 1)
        self.assertEqual(car_rows[0][0], "BMW")
        self.assertEqual(car_rows[0][1], "M5")

        ws_users = wb["Пользователи"]
        user_headers = [cell.value for cell in ws_users[1]]
        self.assertNotIn("Пароль", user_headers)
        self.assertIn("Имя пользователя", user_headers)

    def test_export_formula_injection_is_prefixed(self):
        url = reverse("report_export")
        response = self.client.post(
            url,
            data={
                "tables": ["shop.category"],
                "fields__shop.category": ["name"],
            },
        )
        self.assertEqual(response.status_code, 200)
        wb = load_workbook(filename=BytesIO(response.content))
        ws = wb["Категории"]
        val = ws["A2"].value
        self.assertTrue(str(val).startswith("'=SUM(1,1)"), f"Ожидалось экранирование формулы, получено: {val}")

    def test_export_without_selection_shows_error_message(self):
        url = reverse("report_export")
        response = self.client.post(url, data={})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Выберите хотя бы одну таблицу и поля.")