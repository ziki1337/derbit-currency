from celery import Celery
from app.core.config import settings
from app.tasks.beat_schedule import beat_schedule


celery_app = Celery(
    "deribit",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.fetch_prices"],
)

celery_app.conf.task_routes = {"app.tasks.fetch_prices.*": {"queue": "prices"}}
celery_app.conf.beat_schedule = beat_schedule
