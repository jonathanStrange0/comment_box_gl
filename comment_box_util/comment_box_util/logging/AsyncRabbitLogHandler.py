import logging
import json
import pika
import asyncio
import aio_pika


class AsyncRabbitMQHandler(logging.Handler):
    """A custom logging handler that asynchronously sends log messages to a RabbitMQ channel.

    This handler serializes log records into JSON format and publishes them to a RabbitMQ
    exchange for further processing and storage.

    Attributes:
        amqp_url (str): The RabbitMQ connection URL.
        exchange (str): The name of the RabbitMQ exchange to use.
        queue (str): The name of the RabbitMQ queue to bind to the exchange.
        loop (asyncio.AbstractEventLoop): The asyncio event loop.

    """

    def __init__(self, amqp_url, exchange, queue):
        """Initialize the AsyncRabbitMQHandler.

        Args:
            amqp_url (str): The RabbitMQ connection URL.
            exchange (str): The name of the RabbitMQ exchange to use.
            queue (str): The name of the RabbitMQ queue to bind to the exchange.

        """
        logging.Handler.__init__(self)
        self.amqp_url = amqp_url
        self.exchange = exchange
        self.queue = queue
        self.loop = asyncio.get_event_loop()

    async def connect(self):
        """Connect to RabbitMQ and set up the channel and queue.

        This method establishes a connection to RabbitMQ using the specified AMQP URL,
        declares the exchange, and binds the queue to the exchange.

        """
        self.connection = await aio_pika.connect_robust(self.amqp_url, loop=self.loop)
        self.channel = await self.connection.channel()

        await self.channel.declare_exchange(self.exchange, aio_pika.ExchangeType.FANOUT)
        self.queue = await self.channel.declare_queue(self.queue)
        await self.queue.bind(self.exchange)

    async def close(self):
        """Close the RabbitMQ connection.

        This method closes the RabbitMQ connection and cleans up associated resources.

        """
        try:
            if self.connection:
                await self.connection.close()
        except Exception:
            logging.info('No connection to close.')

    async def emit(self, record):
        """Send the log record to RabbitMQ.

        This method serializes the log record into JSON format and publishes it to
        the RabbitMQ exchange.

        Args:
            record (logging.LogRecord): The log record to be sent.

        """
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
