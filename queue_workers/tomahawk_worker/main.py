from rabbitmq_connection import RabbitMQConnection
import asyncio
import logging

# import aio_pika
import os
from callbacks.score import score_comment
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def main():
    connection = RabbitMQConnection(
        amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
        exchange_name="scoring",
        exchange_type="direct",
        queue_name="scoring",
    )
    await connection.connect()

    async def callback(message):
        # async with message.process():
        logging.info(message)

    await connection.consume(callback=score_comment)

    await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
