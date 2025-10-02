import logging
from cachetools import TTLCache, cached
from functools import lru_cache
from app.util.timer import time_function
from slack_sdk import WebClient
from slack_bolt.authorization import AuthorizeResult
from app.auth.get_auth_token import get_auth_token
import os

import aiohttp
import asyncio
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


cache = TTLCache(maxsize=128, ttl=300)


@time_function
async def authorize(enterprise_id, team_id, logger, client: WebClient):
    id = enterprise_id or team_id

    if id in cache:
        future = cache[id]
        if future.done():
            result = future.result()
        else:
            result = await future
    else:
        future = asyncio.ensure_future(compute_authorize_result(enterprise_id, team_id))
        cache[id] = future
        result = await future

    return result


async def compute_authorize_result(enterprise_id: str, team_id: str) -> AuthorizeResult:
    token, ent_id = await get_auth_token(slack_team_id=team_id)
    logging.info(msg=f"token: {token}, ent_id: {ent_id}")
    auth_header = {"Authorization": f"Bearer {token}"}

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f'{os.environ.get("NGROK_HOST")}/db/slack_auth',
            params={"enterprise_id": ent_id},
            headers=auth_header,
        ) as resp:
            logging.info(f"GET {resp.url} returned {resp.status}")
            auth = await resp.json() if resp.status == 200 else None

    result = AuthorizeResult(
        enterprise_id=enterprise_id,  # not the comment box enterprise id, but slack's
        team_id=team_id,
        bot_token=auth["accessToken"],
        bot_id=auth["botId"],
        bot_user_id=auth["botUserId"],
    )

    return result


def flush_user_from_cache(enterprise_id=None, team_id=None):
    id = enterprise_id or team_id
    logging.info(f"flushing {id} from cache {cache}")
    if id in cache:
        del cache[id]
    logging.info(f"flushed {id} from cache {cache}")
