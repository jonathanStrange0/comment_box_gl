import asyncio
import logging
import os

import aio_pika
# from rabbitmq_connection import RabbitMQConnection
from callbacks.write_vote import record_vote
from callbacks.record_comment import record_comment
# from RabbitLogHandler import AsyncRabbitMQHandler
from comment_box_util.logging.AsyncRabbitLogHandler import  AsyncRabbitMQHandler
from comment_box_util.rabbit.rabbitmq_connection import RabbitMQConnection

from dotenv import load_dotenv

load_dotenv()
# from callbacks.post_message_callback import post_slack_message

# logging.basicConfig(level=logging.INFO)
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger("test_logger")

rabbit_handler = AsyncRabbitMQHandler(
    amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
    exchange="logging",
    queue="logging",
)

logger.addHandler(rabbit_handler)

# fh = logging.FileHandler("logs.log")
# fh.setLevel(logging.INFO)
# logger.addHandler(fh)

logger.info("testing the logger")


async def main():
    """
    Thsi is the main funtion that will serve as a message router for database actions.

    There are many reasons we may want to have a message sent to the database, eg:
        - add a comment record
        - add a vote record
        - add a user record
        - etc.
    While it would be possible to use a topic exchange and host multiple worker queues for each, that would require multiple docker containers to be spun up and managed. (one for each queue).
    Instead, we will use a single worker queue and use the routing key to determine what action to take.

    The callback functions will be stored in a dictionary, with the routing key as the key, and the callback function as the value. This way, we can have an arbitrary number of callback functions, and we can add new ones without having to spin up a new docker container and host it.

    """

    connection = RabbitMQConnection(
        amqp_url=os.environ.get(
            "RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
        exchange_name="db",
        queue_name="db",
        binding_keys=["record_vote", "feedback"],
        exchange_type='direct'
    )

    await connection.connect()

    callback_functions = {
        "record_vote": record_vote, "feedback": record_comment}

    await connection.consume(callback=callback_functions)
    logger.info("consumed messages")

    await connection.close()
    rabbit_handler.close()


if __name__ == "__main__":
    asyncio.run(main())
