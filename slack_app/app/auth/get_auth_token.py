from concurrent.futures import Future
from cachetools import TTLCache, cached
from app.util.timer import time_function
import aiohttp
import asyncio
import logging
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

cache = TTLCache(maxsize=128, ttl=43_200)



@time_function
async def get_auth_token(enterprise_id: str = None, slack_team_id: str = None, user_id: str = None, session: aiohttp.ClientSession = None):

    id = enterprise_id or slack_team_id or user_id
    if id in cache:
        future = cache[id]
        if future.done():
            result = future.result()
        else:
            result = await future
    else:
        future = asyncio.ensure_future(compute_auth_token(
            enterprise_id=enterprise_id, slack_team_id=slack_team_id, user_id=user_id, session=session))
        cache[id] = future
        result = await future

    return result


async def compute_auth_token(enterprise_id: str = None, slack_team_id: str = None, user_id: str = None, session: aiohttp.ClientSession = None):
    ent_id = None
    if not session:
        async with aiohttp.ClientSession() as session:
            async with session.post(f'http://db/token', json={'enterprise_id': enterprise_id, 'team_id': slack_team_id, 'user_id': user_id}) as resp:
                token_res = await resp.json()
                logging.info(f'token_res:{token_res}')
                result = token_res['access_token'] if token_res else None
                ent_id = token_res['enterprise_id'] if token_res else None
    else:
        async with session.post(f'http://db/token', json={'enterprise_id': enterprise_id, 'team_id': slack_team_id, 'user_id': user_id}) as resp:
            token_res = await resp.json()
            logging.info(f'token_res:{token_res}')
            result = token_res['access_token'] if token_res else None
            ent_id = token_res['enterprise_id'] if token_res else None

    return result, ent_id
