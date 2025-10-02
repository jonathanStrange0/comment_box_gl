import asyncio
import logging
import os
import json
import aiohttp
import aio_pika
from rabbitmq_connection import RabbitMQConnection
# from callbacks.write_vote import record_vote
# from callbacks.record_comment import record_comment

from dotenv import load_dotenv

load_dotenv()
# from callbacks.post_message_callback import post_slack_message

# logging.basicConfig(level=logging.INFO)
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s",
    datefmt="%H:%M:%S",
    level=logging.DEBUG
)
logger = logging.getLogger("test_logger")

# fh = logging.FileHandler("logs.log")
logger.setLevel(logging.DEBUG)
# logger.addHandler(fh)

# logger.info("testing the logger")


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
        exchange_name="logging",
        queue_name="logging",
        exchange_type='fanout'
    )
    await connection.connect()
    # logger.info("made connection to rabbit")

    # callback_functions = {
    #     "record_vote": record_vote, "feedback": record_comment}

    async def callback(message):
        # async with message.process():
        # seririalize message as json
        logger.info(message)

    async def make_authenticated_request(message):
        url = 'http://openobserve:5080/api/default/default/_json'
        username = os.environ.get('OPENOBSERVE_USER') 
        password = os.environ.get('OPENOBSERVE_PASSWORD')

        # logger.info(f'making request to {url}, with message: {message}')
        auth = aiohttp.BasicAuth(username, password)
        headers = {'Authorization': auth.encode(
        ), 'Content-Type': 'application/json'}
        try:
            # logger.info('trying to make request')
            async with aiohttp.ClientSession() as session:
                # logger.info('made session')
                async with session.post(url, headers=headers, json=[json.loads(message)]) as response:
                    # logger.info('made request')
                    # logger.info(f'response status code: {response.status}')
                    data = await response.text()
                    logger.debug(data)
        except Exception as e:
            logger.error(e)
            raise e

    await connection.consume(callback=make_authenticated_request)
    logger.info("consumed messages")

    await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
