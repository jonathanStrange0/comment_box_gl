import aiohttp
import logging
import json
import os
from rabbitmq_connection import RabbitMQConnection

from comment_box_util.logging.AsyncRabbitLogHandler import AsyncRabbitMQHandler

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


async def record_vote(data: str):
    data = json.loads(data)
    vote = data["vote_dict"]
    auth_header = data["auth_header"]

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"http://db/slack_user?slack_user_id={vote['user_id']}", headers=auth_header
            ) as resp:
                user = await resp.json()
                vote_dic = {
                    **vote,
                    "user_id": user["userId"],
                }

                async with session.post(
                    f"http://db/vote", json=vote_dic, headers=auth_header
                ) as resp:
                    logger.info(f"Vote recorded: {await resp.json()}")
                    res = await resp.json()
                    await rabbit_handler.close()
                    return res
    except Exception as e:
        logger.error(f"Error recording vote: {e}")
        await rabbit_handler.close()
