import logging

from app.jobs.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="app.jobs.example_job.example_task", max_retries=3)
def example_task(self, name: str) -> str:
    """
    Dispatch from anywhere:
        from app.jobs.example_job import example_task
        example_task.delay("world")
        example_task.apply_async(args=["world"], countdown=10)
    """
    try:
        logger.info(f"example_task started | name={name}")
        result = f"Hello, {name}!"
        logger.info(f"example_task done | result={result}")
        return result
    except Exception as exc:
        logger.exception(f"example_task failed | name={name}")
        raise self.retry(exc=exc, countdown=5)
