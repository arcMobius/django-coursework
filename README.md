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

## Запуск в Docker

Запустите Docker Desktop. Из корня репозитория выполните:

```bash
docker compose build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py seed_demo
docker compose run --rm web python manage.py test
docker compose up -d
```

Откройте `http://127.0.0.1:8001/api/artworks/`. Каталог содержит 11 работ.
Для остановки выполните `docker compose down`. SQLite хранится в томе
`portfolio_data`, поэтому при следующем запуске достаточно `docker compose up -d`.

## Проверка после запуска

На Mac используйте порт 8000, в Docker — 8001. До проверки загрузите демо-данные.

| Пользователь | Пароль демо-базы | Назначение |
| --- | --- | --- |
| `anna` | `Anna-demo-09` | Покупатель |
| `boris` | `Boris-demo-09` | Покупатель с исходным обращением |
| `manager` | `Manager-demo-09` | Управление каталогом через `/admin/` |

1. Без входа откройте `/api/artworks/?technique=2`. Ожидается `200`, в выдаче работы № 7 и № 8.
2. Войдите через `/api-auth/login/?next=/api/inquiries/` как `anna`.
3. Отправьте `POST /api/inquiries/` с телом `{"artwork": 7, "message": "Цена с рамой?"}`.
   Ожидается `201`. Номер обращения возьмите из поля `id` ответа.
4. Повторите запрос с `artwork: 8`. Ожидается `400` с ошибкой поля `artwork`.
5. Чтобы убрать успешное обращение, отправьте `DELETE /api/inquiries/{id}/`.
   Ожидается `204`.

Для Excel откройте [инструкцию и примеры](docs/exports.md).

## Четыре способа фильтрации

| Источник условия | Запрос | Результат на чистой демо-базе |
| --- | --- | --- |
| Именованный аргумент пути `technique_id` | `GET /api/techniques/2/artworks/` | Работы № 8 и № 7 |
| `DjangoFilterBackend` с `ArtworkFilter` | `GET /api/artworks/?framed=true` | Работы № 3, 8, 7, 9 и 10 |
| `request.query_params` | `GET /api/artworks/?min_year=2025` | Работы № 1, 4, 8, 5 и 11 |
| `request.user` | `GET /api/inquiries/` после входа | У Бориса исходное обращение № 1, у Анны список пуст |

Для `min_year` допустим целый год от 1 до 9999. Граница включается.
Запрос `?min_year=abc` возвращает `400` с ошибкой поля `min_year`.
