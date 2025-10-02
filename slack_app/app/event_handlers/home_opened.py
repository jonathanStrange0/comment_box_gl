import json
import os
import requests
from app.message_interfaces.app_home_view import app_home_view
from app.auth.get_auth_token import get_auth_token
from app.workers.get_create_user import get_create_user


async def handle_app_home_opened_events(body, logger, client, event):
    # logger.info(json.dumps(body, indent=4))
    # try:
    # token = await get_auth_token(slack_team_id=body['team_id'])
    # auth_header = {'Authorization': f'Bearer {token}'}

    user_info = await client.users_info(
        user=event["user"])
    #return the user id from the db through the slack_user object
    slack_user_id, is_new = await get_create_user(
        slack_user=user_info, team={'id': body['team_id']})
    # # slack_user_id = requests.get(
    # #     f'{os.environ.get("NGROK_HOST")}/db/slack_user?slack_user_id={event["user"]}', headers=auth_header)
    # # slack_user_id = slack_user_id.json()
    # logger.info(f'user_id: {slack_user_id}')
    # views.publish is the method that your app uses to push a view to the Home tab
    await client.views_publish(
        # the user that opened your app's app home
        user_id=event["user"],
        # the view object that appears in the app home
        view=app_home_view(user_id=slack_user_id)
    )

    # except Exception as e:
    #     logger.error(f"Error publishing home tab: {e}")
