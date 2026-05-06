"""
Example Celery task.

Dispatch from anywhere:
    from app.workers.tasks.example_task import say_hello
    say_hello.delay("world")            # fire-and-forget
    say_hello.apply_async(args=["world"], countdown=10)  # delayed
"""
import logging

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, name="example.say_hello", max_retries=3)
def say_hello(self, name: str) -> str:
    try:
        logger.info(f"say_hello task started | name={name}")
        result = f"Hello, {name}!"
        logger.info(f"say_hello task done | result={result}")
        return result
    except Exception as exc:
        logger.exception(f"say_hello task failed | name={name}")
        raise self.retry(exc=exc, countdown=5)
