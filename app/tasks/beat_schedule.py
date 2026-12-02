from celery.schedules import crontab


beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "app.tasks.fetch_prices.fetch_prices_task",
        "schedule": crontab(minute="*"),
    },
}
