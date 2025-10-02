import logging
import json
import pika
import asyncio
import aio_pika


class RabbitMQHandler(logging.Handler):
    def __init__(self, amqp_url, exchange, queue):
        logging.Handler.__init__(self)
        self.exchange = exchange
        self.queue = queue
        self.connection = pika.BlockingConnection(pika.URLParameters(amqp_url))
        self.channel = self.connection.channel()
        self.channel.exchange_declare(
            exchange=self.exchange, exchange_type='fanout')  # declare exchange
        self.channel.queue_bind(exchange=self.exchange,
                                queue=self.queue)  # bind queue to exchange

    def emit(self, record):
        # Use the json module to serialize the log record dict
        try:
            log_entry = {"message": self.format(
                record),
                "timestamp": record.created,
                "level": record.levelname,
                "pathname": record.pathname,
                "module": record.module,
                "filename": record.filename,
                "funcName": record.funcName,
                "lineno": record.lineno,
                "message": record.message
            }

            self.channel.basic_publish(
                exchange=self.exchange, routing_key=self.queue, body=json.dumps(log_entry))
        except Exception as e:
            logging.error('Error while publishing log message.')
            logging.error(e)

    def close(self):
        try:
            self.connection.close()
        except Exception:
            logging.info('No connection to close.')


class RabbitMQHandler(logging.Handler):
    def __init__(self, amqp_url, exchange, queue):
        logging.Handler.__init__(self)
        self.exchange = exchange
        self.queue = queue
        self.connection = pika.BlockingConnection(pika.URLParameters(amqp_url))
        self.channel = self.connection.channel()
        self.channel.exchange_declare(
            exchange=self.exchange, exchange_type='fanout')  # declare exchange
        self.channel.queue_bind(exchange=self.exchange,
                                queue=self.queue)  # bind queue to exchange

    def emit(self, record):
        # Use the json module to serialize the log record dict
        try:
            log_entry = {"message": self.format(
                record),
                "timestamp": record.created,
                "level": record.levelname,
                "filename": record.filename,
                "lineno": record.lineno,
                "funcName": record.funcName}

            self.channel.basic_publish(
                exchange=self.exchange, routing_key=self.queue, body=json.dumps(log_entry))
        except Exception as e:
            logging.error('Error while publishing log message.')
            logging.error(e)

    def close(self):
        try:
            self.connection.close()
        except Exception:
            logging.info('No connection to close.')


