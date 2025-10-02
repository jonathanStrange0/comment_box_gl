# look for a user from the database based on their slack user id
# if there is no user there, create one
# create thier User entity
# create their slackUser entity
from app.auth.get_auth_token import get_auth_token
import requests
import aiohttp
import json
import logging
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def get_create_user(slack_user: dict = None, team: dict = None, output_channel: str = None):


    async with aiohttp.ClientSession() as session:
        # Done: Get jwt for requests
        token,_ = await get_auth_token(slack_team_id=team["id"],session=session)
        auth_header = {'Authorization': f'Bearer {token}'}
        async with session.get(f'http://db/slack_user?slack_user_id={slack_user["user"]["id"]}', headers=auth_header) as resp:
            # res = await resp.json()
            if resp.status == 200:
                slack_user_obj = await resp.json()
                return slack_user_obj['userId'], False
            else:
                ent_res = await session.get(
                    f'http://db/enterprise?slack_team_id={team["id"]}', headers=auth_header)
                ent_res = await ent_res.json()
                # create user
                user_dict = {
                    "name": slack_user['user']['profile']['real_name_normalized'],
                    "email": slack_user['user']['profile']['email'],
                    # "emailVerified": None,
                    "image": slack_user['user']['profile']['image_original'],
                    # "admin": False,
                    "enterpriseId": ent_res['id']
                }

                user = await session.post('http://db/user',
                                          json=user_dict, headers=auth_header)
                if user.status == 409:
                    user = await session.get('http://db/user',
                                             params={'email': user_dict['email']}, headers=auth_header)
                user = await user.json()
                # create slack user
                slack_user_dict = {
                    "authObject": {},
                    "teamId": team['id'],
                    "teamName": team['domain'] if 'domain' in team.keys() else ent_res['name'],
                    "botId": "",
                    "botUserId": "",
                    "accessToken": "",
                    "slackUserId": slack_user['user']['id'],
                    "userId": user['id'],
                    "outputChannel": output_channel
                }
                slack_user = await session.post('http://db/slack_user',
                                                json=slack_user_dict, headers=auth_header)
                slack_user = await slack_user.json()
                return slack_user['userId'], True
