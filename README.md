# Deribit Price Tracker

Сервис получает индексные цены `btc_usd` и `eth_usd` с Deribit раз в минуту,
сохраняет их в PostgreSQL и предоставляет HTTP API для чтения истории.

## Возможности

- Получение index price через публичный API Deribit.
- Периодический сбор цен раз в минуту с помощью Celery Beat и Celery Worker.
- Хранение тикера, цены и времени получения в PostgreSQL.
- Получение истории цен, последней цены и цен за дату через FastAPI.
- Кэширование ответов API в Redis.

## Технологии

- Python 3.12
- FastAPI и Pydantic
- PostgreSQL и SQLAlchemy Async
- aiohttp
- Celery и Redis
- Docker Compose

## Запуск через Docker Compose

Это рекомендуемый способ запустить всё приложение: Compose поднимает пять
сервисов - FastAPI, PostgreSQL, Redis, Celery Worker и Celery Beat.

1. Создайте локальный файл конфигурации:

   Скопируйте env.example и переименуйте в .env

2. В `.env` укажите адрес Redis внутри сети Docker:

   REDIS_URL=redis://redis:6379/0

   В `.env.example` адрес PostgreSQL уже настроен для Compose:
   `DATABASE_URL=postgresql+asyncpg://deribit:deribit_password@db:5432/deribit`.
   Имена `db` и `redis` — имена сервисов в `docker-compose.yml`

3. Соберите образы и запустите сервисы:

   docker compose up --build -d

API будет доступно на `http://localhost:8000`. Порт можно изменить через
`APP_PORT` в `.env`.

При первом запуске API создаёт таблицы по SQLAlchemy-моделям. Если в таблице
`tracked_tickers` нет активных тикеров, приложение добавляет `btc_usd` и
`eth_usd`.

## Настройки

Основные переменные `.env`:

| Переменная | Назначение |
| --- | --- |
| `DATABASE_URL` | Подключение к PostgreSQL. В Docker хост - `db`, при локальном запуске на компьютере - `localhost`. |
| `REDIS_URL` | Подключение к Redis. В Docker хост - `redis`, при локальном запуске на компьютере - `localhost`. |
| `DERIBIT_API_URL` | Базовый URL API Deribit. |
| `APP_NAME` | Имя приложения в документации FastAPI. |
| `APP_ENV` | Окружение приложения. |
| `POSTGRES_USER` | Пользователь PostgreSQL для Compose. |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL для Compose. Замените значение по умолчанию для не локального окружения. |
| `POSTGRES_DB` | Имя базы PostgreSQL для Compose. |
| `APP_PORT` | Порт API на хосте. |
| `DB_PORT` | Порт PostgreSQL на хосте. |
| `REDIS_PORT` | Порт Redis на хосте. |

`DATABASE_URL` и `REDIS_URL` должны соответствовать способу запуска. В Docker
используйте `db` и `redis`; если запускаете Python-процесс непосредственно на
компьютере, используйте `localhost`.

## API

Все методы чтения используют `GET`. Параметр `ticker` обязателен. Допустимы
тикеры из латиницы и символа `_`, например `btc_usd` и `eth_usd`.

| Метод и путь | Query-параметры | Результат |
| --- | --- | --- |
| `GET /prices/all` | `ticker` | Все сохранённые записи по тикеру. Если записей нет, вернётся пустой `items`. |
| `GET /prices/last` | `ticker` | Последняя цена по UNIX timestamp. Если записи нет, вернётся HTTP 404. |
| `GET /prices/date` | `ticker`, `filter_date` | Записи за дату в формате `YYYY-MM-DD`. Если записей нет, вернётся HTTP 404. |
| `GET /health` | - | Проверка доступности API. |

Примеры запросов:

```text
GET http://localhost:8000/prices/all?ticker=btc_usd
GET http://localhost:8000/prices/last?ticker=eth_usd
GET http://localhost:8000/prices/date?ticker=btc_usd&filter_date=2026-12-01
GET http://localhost:8000/health
```

Для `/prices/all` и `/prices/date` ответ имеет вид:

```json
{
  "items": [
    {
      "ticker": "btc_usd",
      "price": 60000.5,
      "timestamp": 1796149260,
      "created_at": "2026-12-01T12:00:00Z"
    }
  ]
}
```

Для `/prices/last` запись возвращается в поле `item`:

```json
{
  "item": {
    "ticker": "btc_usd",
    "price": 60000.5,
    "timestamp": 1796149260,
    "created_at": "2026-12-01T12:00:00Z"
  }
}
```

`timestamp` — UNIX timestamp в секундах, который задача фиксирует при запуске
цикла сбора. `created_at` — время создания записи в базе. Фильтр `filter_date`
применяется к дате `created_at`.
Некорректные или отсутствующие обязательные query-параметры отклоняются FastAPI
с HTTP 422. При отсутствии цены для `/prices/last` или `/prices/date` API
возвращает HTTP 404 с объектом `{"error": "..."}`.

Интерактивная документация OpenAPI доступна по адресу
`http://localhost:8000/docs`, схема API — `http://localhost:8000/openapi.json`.

## Локальная разработка и тесты

Для запуска Python-кода непосредственно на компьютере нужны Python 3.12,
PostgreSQL и Redis. Создайте окружение и установите зависимости:

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env

Для локального запуска измените в `.env` адреса на `localhost`, например:

DATABASE_URL=postgresql+asyncpg://deribit:deribit_password@localhost:5432/deribit
REDIS_URL=redis://localhost:6379/0

Затем запустите API:

python -m uvicorn app.main:app --reload

Для запуска только PostgreSQL и Redis в Docker (если они не установлены
локально) используйте `docker compose up -d db redis`. Для периодического
сбора цен должны также работать Celery Worker и Celery Beat. Для их запуска
через Compose верните в `.env` адреса сервисов Docker (`db` и `redis`), затем
запустите весь стек командой `docker compose up --build -d`.

Запуск unit-тестов из корня проекта:

python -m pytest -q

Тесты изолируют сервисы от внешних API и базы данных с помощью моков; для их
запуска не требуется доступ к Deribit или PostgreSQL.

## Design decisions

- **Разделение ответственности.** FastAPI-контроллеры обрабатывают HTTP и DTO,
  `PricesService` содержит прикладную логику, а `SqlAlchemyPricesRepository`
  отвечает за хранение. Клиент Deribit выделен в отдельный модуль.
- **Зависимость сервиса от интерфейса репозитория.** Сервис работает через
  `PricesRepository`, поэтому его можно тестировать без SQLAlchemy и настоящей
  базы данных.
- **Асинхронный ввод-вывод.** HTTP-запросы к Deribit выполняются через aiohttp,
  доступ к PostgreSQL — через SQLAlchemy Async. Celery запускает задачу
  синхронно, а асинхронную часть - через `asyncio.run`.
- **Планировщик отделён от обработчика задачи.** Celery Beat запускает задачу
  раз в минуту, а отдельный Celery Worker выполняет сбор цен. Активные тикеры
  читаются из `tracked_tickers`, поэтому набор инструментов хранится в базе.
- **Время выборки и время записи хранятся отдельно.** `timestamp` фиксирует
  UNIX-время получения цены, а `created_at` задаётся базой при создании строки.
  Фильтрация по календарной дате использует `created_at`.
- **Redis используется для очереди и кэша.** Он является брокером Celery и
  хранилищем кэшированных ответов API. Кэш имеет TTL по умолчанию 120 секунд и
  инвалидируется при переходе на следующую минуту(ВАЖНО - мы не сверяем разницу текущего времени и кэша в минуту. Логика рассчитана именно на сверку минуты как маркера).
- **Количество контейнеров.** Хоть в ТЗ и было сказано про 2 контейнера (база + приложение), я посчитал, что архитектурно будет некорректно размещать все в двух контейнерах. Это плохо масштабируется, дебажится, при отказе какого либо компонента системы - ляжет все. +лишняя нагрузка на основной процесс.
