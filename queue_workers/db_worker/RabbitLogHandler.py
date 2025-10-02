import asyncio
import aio_pika
import logging
import json
import pika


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


class AsyncRabbitMQHandler(logging.Handler):
    def __init__(self, amqp_url, exchange, queue):
        logging.Handler.__init__(self)
        self.exchange = exchange
        self.queue = queue
        self.amqp_url = amqp_url
        self.loop = asyncio.get_event_loop()

    async def connect(self):
        self.connection = await aio_pika.connect_robust(self.amqp_url, loop=self.loop)
        self.channel = await self.connection.channel()

        await self.channel.declare_exchange(self.exchange, aio_pika.ExchangeType.FANOUT)
        self.queue = await self.channel.declare_queue(self.queue)
        await self.queue.bind(self.exchange)

    async def close(self):
        try:
            if self.connection:
                await self.connection.close()
        except Exception:
            logging.info('No connection to close.')

    async def emit(self, record):
        try:
            log_entry = {
                "message": self.format(record),
                "timestamp": record.created,
                "level": record.levelname,
                "filename": record.filename,
                "lineno": record.lineno,
                "funcName": record.funcName
            }

            async with self.channel:
                await self.channel.default_exchange.publish(
                    aio_pika.Message(body=json.dumps(log_entry).encode()),
                    routing_key=self.queue.name
                )
        except Exception as e:
            logging.error('Error while publishing log message.')
            logging.error(e)
