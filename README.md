# Портфолио художника

Курсовая работа по Django и Django REST Framework, вариант 09.
Посетитель просматривает каталог работ. После входа покупатель может
отправить обращение по работе в продаже, увидеть свои обращения и удалить
своё обращение. Менеджер работает с каталогом и экспортирует данные в XLSX.

## Локальный запуск

Python 3.12, Django 5.2.20, Django REST Framework 3.18.3.
Из корня репозитория выполните:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Каталог доступен по адресу `http://127.0.0.1:8000/api/artworks/`.
Примеры запросов и сценарий проверки доступны в [материалах к защите](docs/defense.md).

## Тесты и линтер

```bash
python -m pip install -r requirements-dev.txt
python manage.py test
python -m pylint gallery config
```

Pylint проверяет код приложения `gallery`, в том числе тесты, и настройки
проекта `config`. Исключена папка `migrations` с файлами, которые генерирует
Django. Для успешного запуска требуется оценка не ниже 9/10 и отсутствие
ошибок.
