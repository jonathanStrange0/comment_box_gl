# main.py

from fastapi import FastAPI
from celery import Celery

app = FastAPI()
celery = Celery('tasks')
celery.config_from_object('celery/celeryconfig')

@app.post('/send_report')
async def send_report():
    # Enqueue the report generation and sending task
    celery.send_task('tasks.generate_and_send_report')

    return {'message': 'Report generation and sending task enqueued.'}
