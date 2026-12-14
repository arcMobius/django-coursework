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

При локальном запуске используйте `http://127.0.0.1:8000`, в Docker —
`http://127.0.0.1:8001`. Результаты ниже рассчитаны для чистой базы после `seed_demo`.

| Пользователь | Пароль демо-базы | Назначение |
| --- | --- | --- |
| `anna` | `Anna-demo-09` | Покупатель |
| `boris` | `Boris-demo-09` | Покупатель с исходным обращением |
| `manager` | `Manager-demo-09` | Управление каталогом через `/admin/` |

### Каталог без входа

`GET /api/artworks/` возвращает `200` и 10 работ из 11, а `GET /api/artworks/?page=2`
возвращает только работу № 11. Карточка `GET /api/artworks/7/` даёт `200`,
запрос `GET /api/artworks/99999/` — `404`.

| Запрос | ID работ в `results` |
| --- | --- |
| `GET /api/artworks/?technique=2` | 8, 7 |
| `GET /api/artworks/?year=2025` | 1, 4, 8, 5, 11 |
| `GET /api/artworks/?price_max=50000` | 1, 4, 3, 8, 6, 7, 10, 11 |
| `GET /api/artworks/?framed=true` | 3, 8, 7, 9, 10 |
| `GET /api/artworks/?for_sale=true` | 1, 3, 6, 5, 7, 9, 2, 11 |
| `GET /api/artworks/?technique=2&for_sale=true` | 7 |
| `GET /api/artworks/?year=1800` | Пустой список, статус `200` |
| `GET /api/artworks/?search=пейзаж` | 4, 3, 8 |
| `GET /api/artworks/for-sale/` | 1, 3, 6, 5, 7, 9, 2, 11 |

### Обращения о покупке

Для запросов `POST` в интерфейсе DRF откройте форму под ответом, выберите
**Raw data** и тип `application/json`, вставьте тело запроса и нажмите **POST**.

1. Без входа откройте `/api/artworks/?technique=2`. Обе акварели видны в каталоге.
2. Войдите через `/api-auth/login/?next=/api/inquiries/` как `anna`.
3. Отправьте `POST /api/inquiries/` с телом `{"artwork": 7, "message": "Цена с рамой?"}`.
   Ожидается `201`. Номер обращения возьмите из поля `id` ответа.
4. Повторите запрос с `artwork: 8`. Ожидается `400` с ошибкой поля `artwork`.
5. Откройте `GET /api/inquiries/`. На чистой демо-базе в личном списке будет одно
   обращение к работе № 7. Удаление чужого обращения `DELETE /api/inquiries/1/`
   даёт `404`. Удаление своего `DELETE /api/inquiries/{id}/` даёт `204`.
   Подставьте `id` из ответа на создание, откройте адрес и нажмите **DELETE**.

Обращение также можно создать из карточки работы. Под `anna` откройте
`/api/artworks/7/create-inquiries/` и отправьте `POST` с телом
`{"message": "Цена с рамой?"}`. При открытии этого адреса или адреса удаления
браузер сначала отправляет `GET` и показывает `405`. Нужная кнопка есть на странице.
Ответ на `POST` содержит `201`, `artwork: 7` и ID владельца.
Тот же `POST` на `/api/artworks/8/create-inquiries/` даёт `400` по полю `artwork`.
Без входа оба способа создания возвращают `403`. Неудачные запросы не добавляют
записей. Успешное обращение можно удалить из личного списка.

### Подборки из двух ORM-запросов

Откройте `python manage.py shell` или, если сервер запущен в контейнере,
`docker compose exec web python manage.py shell`. Выполните:

```python
from gallery.queries import exhibition, unframed

list(exhibition(2).values_list("pk", flat=True))  # [7]
list(unframed().values_list("pk", flat=True))     # [1, 5, 6, 11]
```

В подборке для выставки работа № 8 исключена из-за статуса продажи. В подборке
без рамы работа № 5 проходит по году, № 6 — по цене, а № 7 исключена из-за рамы.

### Админка, история и Excel

Войдите как `manager` через `/admin/` и откройте `/admin/gallery/artwork/`.
Найдите «Северный берег» поиском или фильтрами «Акварель» и «В продаже».
В карточке № 7 видны разделы «Описание» и «Продажа», а также обращение Бориса.
Откройте `/admin/gallery/artwork/7/history/` и проверьте две версии цены —
42 000 и 48 000 рублей. Откройте обе записи истории, чтобы сверить значения.

Для прайса оставьте только фильтр «В продаже» → «Да» и нажмите «Экспорт».
В XLSX будет 8 строк с работами. Добавьте «В раме» → «Нет» и повторите выгрузку
для мастерской. В файле будет 5 строк. Если сбросить фильтры, найти `zzz404`
и нажать «Экспорт», в файле останутся заголовки. Подробнее см. [примеры XLSX](docs/exports.md).

### Проверка года и цены

Чтобы проверить правила без изменения демо-каталога, выполните
`python manage.py test gallery.tests.test_rules`. Для ручной проверки на отдельной
демо-базе войдите как `manager` и отправьте `POST /api/artworks/` с телом:

```json
{"title": "Берег", "technique": 2, "year": 2025, "for_sale": true, "price": "0.01"}
```

Ожидается `201`. С теми же данными, но с `year: 9999`, ожидается `400` по полю
`year`. Отдельно повторите исходный запрос с `price: "0.00"` и получите `400`
по полю `price`. После двух отказов количество работ и данные принятой записи
останутся прежними.

## Четыре способа фильтрации

| Источник условия | Запрос | Результат на чистой демо-базе |
| --- | --- | --- |
| Именованный аргумент пути `technique_id` | `GET /api/techniques/2/artworks/` | Работы № 8 и № 7 |
| `DjangoFilterBackend` с `ArtworkFilter` | `GET /api/artworks/?framed=true` | Работы № 3, 8, 7, 9 и 10 |
| `request.query_params` | `GET /api/artworks/?min_year=2025` | Работы № 1, 4, 8, 5 и 11 |
| `request.user` | `GET /api/inquiries/` после входа | У Бориса исходное обращение № 1, у Анны список пуст |

Для `min_year` допустим целый год от 1 до 9999. Граница включается.
Запрос `?min_year=abc` возвращает `400` с ошибкой поля `min_year`.
