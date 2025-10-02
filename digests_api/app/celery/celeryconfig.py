# celeryconfig.py
import os
from celery.schedules import crontab

broker_url = os.environ.get("RABBITMQ_URL", "amqp://guest:guest@rabbitmq")
result_backend = os.environ.get("DATABASE_URL")
timezone = 'UTC'


beat_schedule = {
    'send_report_weekly': {
        'task': 'tasks.generate_and_send_report',
        'schedule': crontab(day_of_week='monday', hour=0, minute=0),
    },
}
