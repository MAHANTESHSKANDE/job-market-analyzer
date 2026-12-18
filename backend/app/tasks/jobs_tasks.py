from app.tasks.celery_app import celery_app
from app.scrapers.live_jobs import collect_live_jobs
@celery_app.task(name="jobs.refresh_live_jobs")
def refresh_live_jobs():
    return collect_live_jobs()
