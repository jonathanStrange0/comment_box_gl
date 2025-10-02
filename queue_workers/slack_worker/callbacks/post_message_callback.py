import aiohttp
import json
import os

async def post_slack_message(message):
    """
    Post a message to a slack channel
    this function will only ever be called as a way to communicate that something has been done for the related comment. Therefore, we can assume that the bearer token will be passed in the message. 
    """
    async with aiohttp.ClientSession() as session:
        message = json.loads(message)
        auth_header = {"Authorization": f"Bearer {message['token']}"}
        if message.get('type') == 'comment':
            async with session.post(
                f"{os.environ.get('NGROK_HOST')}/slack/post_message",
                json=message,
                headers=auth_header,
            ) as resp:
                return await resp.json()
        elif  message.get('type') == 'scores':
            async with session.post(
                f"{os.environ.get('NGROK_HOST')}/slack/post_message/scores",
                json=message,
                headers=auth_header,
            ) as resp:
                return await resp.json()
        elif message.get('type') == 'user':
            async with session.post(
                f"{os.environ.get('NGROK_HOST')}/slack/post_message/user",
                json=message,
                headers=auth_header,
            ) as resp:
                return await resp.json()

