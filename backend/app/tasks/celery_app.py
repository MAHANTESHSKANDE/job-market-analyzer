from celery import Celery
from app.config import settings
celery_app = Celery(
    "job_market_analyzer",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.jobs_tasks"]
)
celery_app.conf.update(
    timezone="Asia/Kolkata",
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "refresh-live-jobs": {
            "task": "jobs.refresh_live_jobs",
            "schedule": 21600.0
        }
    }
)
