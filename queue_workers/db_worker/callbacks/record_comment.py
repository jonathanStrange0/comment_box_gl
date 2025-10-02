import aiohttp
import logging
import json
import os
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


async def record_comment(data: str):
    data = json.loads(data)
    comment = {
        "comment": data["comment"],
        "value": data["value"],
        'customers': data['customers'],
        "userId": data["userId"],
        "commentUrl": data["message_link"],
        "commentTS": data["message_ts"],
        "commentChannel": data["message_channel"],
    }
    auth_header = data["auth_header"]
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"http://db/comment", json=comment, headers=auth_header
            ) as resp:
                logger.info(f"Comment recorded: {await resp.json()}")
                res = await resp.json()
                await rabbit_handler.close()
                return res
    except Exception as e:
        logger.error(f"Error recording comment: {e}")
        await rabbit_handler.close()
