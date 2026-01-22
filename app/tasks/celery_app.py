from __future__ import annotations

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "deribit_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.fetch_prices"],
)

celery_app.conf.update(
    timezone="UTC",
    beat_schedule={
        "fetch-prices-every-minute": {
            "task": "app.tasks.fetch_prices.fetch_prices",
            "schedule": 60.0,
        }
    },
)

celery_app.autodiscover_tasks(["app"])
