"""
Celery application factory.

Usage:
    Start worker:  celery -A app.workers.celery_app worker --loglevel=info
    Start beat:    celery -A app.workers.celery_app beat --loglevel=info

Make sure USE_CELERY=true and CELERY_BROKER_URL / CELERY_RESULT_BACKEND
are set in your .env file, and that celery + redis are installed:
    pip install celery redis
"""
from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.tasks.example_task",
        # Add more task modules here as you create them
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Jakarta",
    enable_utc=True,
    task_track_started=True,
    # Periodic tasks (beat schedule)
    beat_schedule={
        # Example: run every minute
        # "example-every-minute": {
        #     "task": "app.workers.tasks.example_task.say_hello",
        #     "schedule": 60.0,
        #     "args": ("world",),
        # },
    },
)
