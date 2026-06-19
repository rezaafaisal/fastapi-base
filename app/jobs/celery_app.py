from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.jobs.example_job",
        # Add more job modules here
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone=settings.TIMEZONE,
    enable_utc=True,
    task_track_started=True,
)

celery_app.conf.beat_schedule = {
    # "example-daily": {
    #     "task": "app.jobs.example_job.example_task",
    #     "schedule": crontab(hour=0, minute=0),
    # },
}
