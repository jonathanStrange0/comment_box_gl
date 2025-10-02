import logging
import json
from app.workers.rabbitmq_connection import RabbitMQConnection
import os


class RabbitMQHandler(logging.Handler):
    def __init__(self, host, exchange, queue):
        logging.Handler.__init__(self)
        self.host = host
        self.exchange = exchange
        self.queue = queue
        self.connection = RabbitMQConnection(amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
                                             exchange_name="logx",
                                             queue_name="logq",
                                             exchange_type="direct",)
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=self.queue)

    def emit(self, record):
        # Use the json module to serialize the log record dict
        log_entry = self.format(record)
        self.connection.publish(message=log_entry, routing_key=self.queue)

    def close(self):
        self.connection.close()
