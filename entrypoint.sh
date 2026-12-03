#!/bin/sh
set -e
# Если в репозитории ещё нет миграций — создаём их (после первого запуска закоммитьте папки migrations)
python manage.py makemigrations --noinput
python manage.py migrate --noinput          # создаёт таблицы в PostgreSQL
python manage.py collectstatic --noinput    # собирает статику для WhiteNoise
python manage.py seed_demo                  # админ + демо-контент (идемпотентно)
exec gunicorn drivemaster.wsgi:application --bind 0.0.0.0:8000 --workers 3
