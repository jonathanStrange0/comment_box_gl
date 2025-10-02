from app.auth.get_auth_token import get_auth_token
import requests
import logging
logger = logging.getLogger()
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def get_output_channel(client, output_channel_name: str, team_id: str):
    """get_output_channel will take a slack client and channel name and return the channel id for the desired name. If no channel exists, one is created.

    This function deals with the ephemeral nature of a channel id, always making sure you have the current id for any channel name.

    Args:
        client (slack Client): the instance of a slack client for this bot
        output_channel_name (string): channel name for which you want the id
        team_id (string): id of the slack team (from request)
    Returns:
        channel_id: string value of the unique id associated with a channel name
    """
# TODO: we should first go to the database to get the channel id, if there's not one we can go through the process below. if there is one, we should only go have to check to make sure it's still the right id
    token, _ = await get_auth_token(slack_team_id=team_id)
    auth_header = {'Authorization': f'Bearer {token}'}

    slack_auth = requests.get(
        f'http://db/slack_auth?team_id={team_id}', headers=auth_header)
    if slack_auth.json()['outputChannel']:
        return slack_auth.json()['outputChannel']

    channel_id = ''
    user_conversations = await client.conversations_list()
    logger.info(f'conversations: {user_conversations}')
    if len(user_conversations.data['channels']) > 0:
        logger.info(
            f"received channel list of len {len(user_conversations.data['channels'])}")
        channel_dict = [x for x in
                        user_conversations.data['channels'] if x['name'] == output_channel_name]
        if len(channel_dict) > 0:
            logger.info(
                'setting channel id based on dictionary response:', channel_dict[0])
            channel_id = channel_dict[0]['id']
            await update_db(auth_token=token, slack_auth_id=slack_auth.json()[
                      'id'], output_channel_id=channel_dict[0]['id'])
        else:
            logger.info('creating new channel')
            c = create_output_channel(
                client, output_channel_name=output_channel_name, slack_auth_id=slack_auth.json()['id'], token=token)
            channel_id = c
        logger.info(f'channel_id set to {channel_id}')
    else:
        c = create_output_channel(
            client, output_channel_name=output_channel_name, slack_auth_id=slack_auth.json()['id'], token=token)
        channel_id = c
    return channel_id


async def create_output_channel(client, output_channel_name, slack_auth_id, token: str):
    c = None
    try:
        c = await client.conversations_create(name=output_channel_name)
        logger.info(c)

        update_db(auth_token=token, slack_auth_id=slack_auth_id,
                  output_channel_id=c['channel']['id'])

        return c['channel']['id']

    except Exception as e:
        logger.error("Error creating conversation: {}".format(e))


async def update_db(auth_token: str = None, slack_auth_id: str = None, output_channel_id: str = None):
    auth_header = {'Authorization': f'Bearer {auth_token}'}
    # requests.put(
    #     f'http://db/enterprise/{enterprise_id}', json={"slackOutputChannel": c['id']})
    requests.put(
        f'http://db/slack_auth/{slack_auth_id}', json={"outputChannel": output_channel_id}, headers=auth_header)
