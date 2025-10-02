import logging
import asyncio
from cachetools import TTLCache, cached
from concurrent.futures import Future
import aiohttp
import json
import os
from rabbitmq_connection import RabbitMQConnection
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def share_comment_scores(
    target: dict, scores: list, auth_token: str, summary: dict
):
    message = json.dumps(
        {
            "token": auth_token,
            "target": target,
            "scores": scores,
            "summary": summary,
            "type": "scores",
        }
    )
    # publish to slack worker
    connection = RabbitMQConnection(
        amqp_url=os.environ.get("RABBITMQ_URL"),
        exchange_name="slack",
        exchange_type="fanout",
        queue_name="slack",
    )
    await connection.connect()
    await connection.publish(message, routing_key="")
    await connection.close()
