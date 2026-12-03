# DriveMaster (Django + PostgreSQL + Docker)

Автосалон/автосервис: каталог, услуги, новости, заявки, регистрация и вход, админ-панель с выгрузкой в Excel.

## Запуск



Сайт: http://localhost:8000 · Админка: http://localhost:8000/admin/

| Роль | Логин | Пароль |
|---|---|---|
| Администратор | `admin` | `Admin12345!` (из `.env`) |
| Пользователь | `user` | `User12345!` |
| Гость | — без входа — | |

## Соответствие требованиям
| Требование | Где реализовано |
|---|---|
| PostgreSQL, ≥3 связанных таблиц | `shop/models.py`, `accounts/models.py`: Category→Car, Car/Service/User→ServiceRequest, User→News, User↔Profile |
| `created_at`, `updated_at` в абстрактной модели | `core/models.py::TimeStampedModel` |
| Гость / пользователь / администратор | Гость: каталог, услуги, новости. Пользователь (`@login_required`): заявки, «Мои заявки». Админ (`is_staff`): `/admin/` |
| Дата и время обновления контента | `core/context_processors.py` (футер каждой страницы) + «Обновлено» у авто, услуг, новостей |
| Выгрузка xlsx с выбором таблиц и полей | `reports/` — страница `/admin/reports/export/` (ссылка на главной админки) |
| Адаптивность (телефон / планшет / ПК) | `static/css/app.css`: брейкпоинты 600 и 1024 px, viewport meta |
| Docker | `Dockerfile`, `docker-compose.yml` (web + db, healthcheck, тома для БД и media) |
| Пароли в БД зашифрованы | Хеш PBKDF2-SHA256 с солью (`settings.PASSWORD_HASHERS`), в xlsx поле `password` не выгружается |
| SQL-инъекции | Только ORM, белый список полей в отчёте, числовые GET-параметры проверяются `isdigit()` |
| XSS | Автоэкранирование шаблонов (`|safe` для пользовательских данных не используется), CSP (`core/middleware.py`), HttpOnly cookie |
| CSRF | `{% csrf_token %}` во всех формах, выход только через POST |

## Коммиты (минимум 3)
```bash
git checkout -b django-backend
git add Dockerfile docker-compose.yml entrypoint.sh requirements.txt .env.example .gitignore .gitattributes .dockerignore manage.py drivemaster
git commit -m "Добавлен каркас Django-проекта и контейнеризация Docker (PostgreSQL)"
git add core shop/models.py shop/admin.py shop/apps.py shop/__init__.py shop/migrations accounts/models.py accounts/admin.py accounts/apps.py accounts/__init__.py accounts/migrations
git commit -m "Модели БД с абстрактной моделью TimeStampedModel"
git add accounts shop templates static README.md
git commit -m "Регистрация/вход, каталог, услуги, новости, заявки, шаблоны и адаптивные стили"
git add reports
git commit -m "Админ: выгрузка выбранных таблиц и полей в xlsx"
git push -u origin django-backend
```
