import aio_pika
import asyncio
import logging 

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

class RabbitMQConnection:
    def __init__(
        self,
        amqp_url: str,
        exchange_name: str,
        queue_name: str = "",
        prefetch_count: int = 10,
        delivery_mode: str = "persistent",
        reconnect_delay: int = 5,
    ):
        self.amqp_url = amqp_url
        self.exchange_name = exchange_name
        self.queue_name = queue_name
        self.prefetch_count = prefetch_count
        self.delivery_mode = delivery_mode
        self.reconnect_delay = reconnect_delay

        self.connection = None
        self.channel = None
        self.exchange = None
        self.queue = None

    async def connect(self):
        while True:
            try:
                self.connection = await aio_pika.connect_robust(self.amqp_url)
                self.channel = await self.connection.channel()
                self.exchange = await self.channel.declare_exchange(
                    self.exchange_name, aio_pika.ExchangeType.FANOUT
                )
                if self.queue_name:
                    self.queue = await self.channel.declare_queue(
                        self.queue_name, durable=True
                    )
                else:
                    self.queue = await self.channel.declare_queue(
                        auto_delete=True, durable=True
                    )
                await self.queue.bind(self.exchange)
                await self.channel.set_qos(prefetch_count=self.prefetch_count)
                break
            except aio_pika.exceptions.AMQPConnectionError as e:
                logging.error(e)
                await asyncio.sleep(self.reconnect_delay)

    async def publish(self, message: str, routing_key: str):
        if not self.exchange:
            raise RuntimeError("Connection not established.")
        # message_props = aio_pika.MessageProperties(
        #     delivery_mode=self.delivery_mode)
        message = aio_pika.Message(body=message.encode())

        await self.exchange.publish(
            message,
            routing_key=routing_key,
        )

    async def consume(self, callback):
        if not self.queue:
            raise RuntimeError("Connection not established.")
        async with self.queue.iterator() as queue_iter:
            async for message in queue_iter:
                # ignore_processed=True is to allow us to manually ack the message
                async with message.process(ignore_processed=True):
                    await callback(
                        message.body.decode()
                    )  # we await the callback to make sure it's finished before we ack the message
                    await message.ack()

    async def close(self):
        if self.connection:
            await self.connection.close()
