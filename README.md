# Deribit Price Collector

Сервис раз в минуту получает index price для `btc_usd` и `eth_usd` с Deribit и сохраняет в PostgreSQL. Предоставляет HTTP API на FastAPI для чтения данных.

## Возможности
- Фоновый сбор данных через Celery (каждую минуту)
- REST API (FastAPI):
  - все сохранённые данные по валюте
  - последняя цена валюты
  - цены по фильтру даты/времени
- PostgreSQL в качестве БД
- aiohttp для HTTP клиента

## Требования
- Python 3.11+
- PostgreSQL
- Redis (broker/ backend для Celery)

## Быстрый старт (локально)
1. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Поднимите PostgreSQL и Redis локально.
3. Скопируйте `.env.example` в `.env` и обновите параметры.
4. Запустите API:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
5. Запустите Celery worker (с beat для расписания):
   ```bash
   celery -A app.tasks.celery_app.celery_app worker --beat --loglevel=info
   ```

## Docker
В репозитории есть `docker-compose.yml` для запуска API, Celery, PostgreSQL и Redis.

```bash
docker compose up --build
```

## API
Все методы — `GET`, у каждого обязательный query-параметр `ticker`.

- Получить все данные по валюте:
  - `GET /prices?ticker=btc_usd`
- Получить последнюю цену:
  - `GET /prices/last?ticker=eth_usd`
- Получить цену с фильтром по дате/времени (UTC):
  - `GET /prices/by-date?ticker=btc_usd&date=2025-01-01`
  - `GET /prices/by-date?ticker=btc_usd&date_from=2025-01-01T00:00:00Z&date_to=2025-01-01T23:59:59Z`

## Design decisions
- **SQLAlchemy (sync)**: упрощает интеграцию с Celery и минимизирует зависимость от asyncio в рабочих процессах.
- **Единый timestamp**: при одном запуске задачи сохраняется один `UNIX timestamp` для всех тикеров — это упрощает сравнение цен в один момент времени.
- **Валидация тикеров**: список поддерживаемых тикеров задаётся через `TICKERS`, запросы с другими тикерами возвращают 400.
- **Celery beat**: расписание закреплено в конфигурации Celery, что делает поведение повторяемым при деплое.

## Тесты (опционально)
```bash
pytest
```

## Переменные окружения
- `DATABASE_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `DERIBIT_BASE_URL`
- `TICKERS`
