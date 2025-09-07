"""Initialize the Django application and Celery."""

from .celery import app as celery_app

__all__ = ('celery_app',)