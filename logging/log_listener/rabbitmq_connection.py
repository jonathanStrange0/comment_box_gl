import aio_pika
import asyncio
import logging

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

exchange_types = {
    "fanout": aio_pika.ExchangeType.FANOUT,
    "direct": aio_pika.ExchangeType.DIRECT,
    "topic": aio_pika.ExchangeType.TOPIC,
}


class RabbitMQConnection:
    def __init__(
        self,
        amqp_url: str,
        exchange_name: str,
        exchange_type: str,
        queue_name: str = "",
        prefetch_count: int = 10,
        delivery_mode: str = "persistent",
        reconnect_delay: int = 5,
    ):
        self.amqp_url = amqp_url
        self.exchange_name = exchange_name
        self.exchange_type = exchange_type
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
                    self.exchange_name, exchange_types[self.exchange_type]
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
        message = aio_pika.Message(
            body=message.encode(),
            headers={"routing_key": routing_key},
        )
        logging.info(f"Publishing message: {message} to {routing_key}")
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


# import pika
# import asyncio

# class RabbitMQConnection:
#     def __init__(
#         self,
#         amqp_url: str,
#         exchange_name: str,
#         exchange_type: str = "direct",
#         queue_name: str = "",
#         prefetch_count: int = 10,
#         delivery_mode: int = 2,
#         reconnect_delay: int = 5,
#     ):
#         self.amqp_url = amqp_url
#         self.exchange_name = exchange_name
#         self.exchange_type = exchange_type
#         self.queue_name = queue_name
#         self.prefetch_count = prefetch_count
#         self.delivery_mode = delivery_mode
#         self.reconnect_delay = reconnect_delay

#         self.connection = None
#         self.channel = None
#         self.exchange = None
#         self.queue = None

#     async def connect(self):
#         while True:
#             try:
#                 parameters = pika.URLParameters(self.amqp_url)
#                 self.connection = await asyncio.to_thread(pika.BlockingConnection, parameters)
#                 self.channel = await asyncio.to_thread(self.connection.channel)
#                 self.exchange = await asyncio.to_thread(
#                     self.channel.exchange_declare,
#                     exchange=self.exchange_name,
#                     exchange_type=self.exchange_type,
#                     auto_delete=False,
#                 )
#                 if self.queue_name:
#                     self.queue = await asyncio.to_thread(
#                         self.channel.queue_declare, queue=self.queue_name, durable=True
#                     )
#                 else:
#                     self.queue = await asyncio.to_thread(
#                         self.channel.queue_declare, durable=True
#                     )
#                 await asyncio.to_thread(
#                     self.channel.queue_bind,
#                     exchange=self.exchange_name,
#                     queue=self.queue.method.queue,
#                 )
#                 await asyncio.to_thread(
#                     self.channel.basic_qos, prefetch_count=self.prefetch_count
#                 )
#                 break
#             except pika.exceptions.AMQPConnectionError:
#                 await asyncio.sleep(self.reconnect_delay)

#     async def publish(self, message: str, routing_key: str):
#         if not self.exchange:
#             raise RuntimeError("Connection not established.")
#         properties = pika.BasicProperties(delivery_mode=self.delivery_mode)
#         await asyncio.to_thread(
#             self.channel.basic_publish,
#             exchange=self.exchange_name,
#             routing_key=routing_key,
#             body=message.encode(),
#             properties=properties,
#         )

#     async def consume(self, callback):
#         if not self.queue:
#             raise RuntimeError("Connection not established.")
#         self.channel.basic_consume(
#             queue=self.queue.method.queue, on_message_callback=self._on_message_callback
#         )

#         async def start_consuming():
#             await asyncio.to_thread(self.channel.start_consuming)

#         async def stop_consuming():
#             await asyncio.to_thread(self.channel.stop_consuming)

#         self.callback = callback
#         self.consuming_task = asyncio.create_task(start_consuming())

#     async def close(self):
#         if self.connection:
#             await asyncio.to_thread(self.channel.stop_consuming)
#             await asyncio.to_thread(self.connection.close)

#     def _on_message_callback(self, channel, method, properties, body):
#         routing_key = method.routing_key
#         callback_func = self.callback.get(routing_key, None)
#         if callback_func:
#             asyncio.create_task(callback_func(body.decode()))
#             self.channel.basic_ack(method.delivery_tag)
#         else:
#             print(f"No callback function found for routing key: {routing_key}")
#             self.channel.basic_reject(method.delivery_tag, requeue=False)

