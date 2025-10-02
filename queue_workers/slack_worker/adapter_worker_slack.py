from rabbitmq_connection import RabbitMQConnection
import asyncio
import logging
import os
from callbacks.post_message_callback import post_slack_message

from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

logging.info(f'rabbitmq url: {os.environ.get("RABBITMQ_URL")}')


async def main():
    connection = RabbitMQConnection(
        amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
        exchange_name="slack",
    )
    await connection.connect()

    async def callback(message):
        # async with message.process():
        logging.info(message)

    await connection.consume(callback=post_slack_message)

    await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
