from rabbitmq_connection import RabbitMQConnection
import asyncio
import logging, os
import aio_pika
from callbacks.sheets_callbacks import add_record_to_sheet

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def main():
    connection = RabbitMQConnection(
        amqp_url=os.environ.get("RABBITMQ_URL", "amqp://guest:guest@rabbitmq"),
        exchange_name="google",
    )
    await connection.connect()

    async def callback(message):
        # async with message.process():
        logging.info(message)

    await connection.consume(callback=add_record_to_sheet)

    await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
