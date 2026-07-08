from celery import Celery

celery_instance = Celery(
    "compliance_workers",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["app.tasks"]  # <--- CRITICAL: Registers tasks after instance initialization
)

celery_instance.conf.update(
    task_track_started=True,
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC"
)