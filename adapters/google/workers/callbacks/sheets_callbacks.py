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


async def add_record_to_sheet(message):
    logging.info(
        f"\n\nadd_record_to_sheet: {json.dumps(json.loads(message), indent=2)}\n\n"
    )
    message = json.loads(message)
    comment = message["comment"]

    user_id = message["userId"]
    token = await get_auth_token(user_id=user_id)

    sheets_api_res = None

    async with aiohttp.ClientSession() as session:
        auth_header = {"Authorization": f"Bearer {token}"}
        async with session.post(
            f"http://google/user/{user_id}/sheet/comment",
            json={
                "title": comment["title"],
                "message": f'{comment["description"]}',
                "customers": message["customers"],
                "reporter": message["user_name"],#["user"]["real_name"],
                "value": message["value"],
            },
            headers=auth_header,
        ) as response:
            sheets_api_res = await response.json()
            logging.info(f"sheets_api_res: {json.dumps(sheets_api_res, indent=2)}")
            message = json.dumps(
                {
                    **message,
                    "token": token,
                    "sheets_res": {"url": sheets_api_res, "status": response.status},
                }
            )

    logging.info(message)

    # publish to slack worker
    connection = RabbitMQConnection(
        amqp_url=os.environ.get('RABBITMQ_URL'), exchange_name="slack"
    )
    await connection.connect()
    await connection.publish(message, routing_key="")
    await connection.close()


logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

cache = TTLCache(maxsize=128, ttl=300)


async def get_auth_token(
    enterprise_id: str = None,
    slack_team_id: str = None,
    user_id: str = None,
    session: aiohttp.ClientSession = None,
):

    id = enterprise_id or slack_team_id or user_id
    if id in cache:
        future = cache[id]
        if future.done():
            result = future.result()
        else:
            result = await future
    else:
        future = asyncio.ensure_future(
            compute_auth_token(
                enterprise_id=enterprise_id,
                slack_team_id=slack_team_id,
                user_id=user_id,
                session=session,
            )
        )
        cache[id] = future
        result = await future

    return result


async def compute_auth_token(
    enterprise_id: str = None,
    slack_team_id: str = None,
    user_id: str = None,
    session: aiohttp.ClientSession = None,
):
    if not session:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"http://db/token",
                json={
                    "enterprise_id": enterprise_id,
                    "team_id": slack_team_id,
                    "user_id": user_id,
                },
            ) as resp:
                token_res = await resp.json()
                # logging.info(f'token_res:{token_res}')
                result = token_res["access_token"] if token_res else None
    else:
        async with session.post(
            f"http://db/token",
            json={
                "enterprise_id": enterprise_id,
                "team_id": slack_team_id,
                "user_id": user_id,
            },
        ) as resp:
            token_res = await resp.json()
            # logging.info(f'token_res:{token_res}')
            result = token_res["access_token"] if token_res else None

    return result
