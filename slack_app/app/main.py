from app.workers.rabbitmq_connection import RabbitMQConnection
import pika
from typing import Union
from fastapi import FastAPI, Request
import logging
from slack_bolt import App
from slack_bolt.async_app import AsyncApp
from slack_bolt.adapter.fastapi import SlackRequestHandler
from slack_bolt.adapter.fastapi.async_handler import AsyncSlackRequestHandler
from app.auth.authorize import authorize, flush_user_from_cache
from app.message_interfaces.feedback_modal import feedback_modal
from app.message_interfaces.output_message import output_message
from app.message_interfaces.other_vote import other_vote
from app.workers.get_output_channel import get_output_channel
from app.workers.get_create_user import get_create_user
from app.workers.votes.log_vote import log_vote
from app.event_handlers.home_opened import handle_app_home_opened_events
from app.auth.get_auth_token import get_auth_token
from app.util.timer import time_function
from app.util.sanitize_dollar_value import sanitize_dollar_value
import os
import json
import time
import requests
import aiohttp
from dotenv import load_dotenv
from app.routers import background_router
from comment_box_util.logging.RabbitLogHandler import RabbitMQHandler

load_dotenv()

logging.basicConfig(level=logging.DEBUG,
                    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

rabbit_handler = RabbitMQHandler(
    amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
    exchange="logging",
    queue="logging",
)

logger = logging.getLogger(__name__)

logger.addHandler(rabbit_handler)  # add rabbitmq handler to logger

app = FastAPI()

slack_app = AsyncApp(
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET"), authorize=authorize
)
app_handler = AsyncSlackRequestHandler(slack_app)

app.include_router(background_router.router, tags=["Background Tasks"])

logging.info("Starting up...")
slash_command = "/" + os.environ.get("COLLECT_FEEDBACK_NAME")
logging.info(f"feedback command: {slash_command}")


@ slack_app.command(slash_command)
async def collect_feedback(ack, client, body, event, message, logger):
    await ack()
    logger.info(json.dumps(body, indent=4))
    # global channel
    # `global res_url
    res_url = body["response_url"]
    channel = body["channel_id"]
    # logger.info(
    #     f'\nchannel {channel}\nresponse url: {res_url}')

    try:
        result = await client.views_open(
            trigger_id=body["trigger_id"], view=feedback_modal(
                user_id=body["user_id"])
        )
        logger.info(result)

    except Exception as e:
        logger.error(f"Error publishing form modal: {e}")


@slack_app.view("submit-feedback")
async def save_feedback(ack, say, body, logger, client):
    await ack()
    # output_channel = get_output_channel(client, 'testing-bots')
    # logger.info(f'have output channel id of {output_channel}')

    # logger.info(json.dumps(body, indent=4))
    responses = body["view"]["state"]["values"]

    # 1.a: get output channel
    output_channel = await get_output_channel(
        client, output_channel_name="comment-box-output", team_id=body["team"]["id"]
    )

    # 1.b: get or create the reporting user
    user_info = await client.users_info(user=body["user"]["id"])
    # logger.info(f'slack user response: {json.dumps(user_info.data, indent=4)}')

    user_id, is_new = await get_create_user(
        slack_user=user_info, team=body["team"], output_channel=output_channel
    )

    # logger.info(f'user: {user_id}')

    # 1.c parse inputs to standard form
    comment = {
        "title": responses["title"]["title_input"]["value"],
        # "who": responses["input_1"]["user_input_1"]["value"],
        # "what": responses["input_2"]["user_input_2"]["value"],
        # "why": responses["input_3"]["user_input_3"]["value"],
        "description": responses["description"]["description_input"]["value"],
    }
    customers = responses["customers"]["customers_input"]["value"].split(",") if responses["customers"]["customers_input"]["value"] else []
    value = float(sanitize_dollar_value(
        responses["value"]["value_input"]["value"])) if responses["value"]["value_input"]["value"] else None
    # user_id = body['user']['id']

    res = await say(
        text="New feedback submitted",
        blocks=output_message(
            title=comment["title"],
            # description=f'As a {comment["who"]}, I want to {comment["what"]}, so I can {comment["why"]}',
            description=comment["description"],
            customers=customers,
            value=value,
            reporter=body["user"]["id"],
            link=None,  # sheets_res
            user_id=user_id,
        ),
        channel=output_channel,
    )
    logger.info(f"output message response: {res}")

    message_link = await client.chat_getPermalink(
        channel=res["channel"], message_ts=res["ts"]
    )
    message_link = message_link["permalink"]
    # 5 post to private message with reporting user
    # await client.chat_postMessage(
    #     channel=body["user"]["id"],
    #     text=f'thank you <@{body["user"]["id"]}> posting your feedback. You may see it\'s recording here: <{message_link}|Feedback>',
    # )

    #############
    # rabbitmq

    connection = RabbitMQConnection(
        amqp_url=os.environ.get(
            "RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
        exchange_name="google",
        exchange_type="fanout",
    )
    db_worker_connection = RabbitMQConnection(
        amqp_url=os.environ.get(
            "RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
        exchange_name="db",
        exchange_type="direct",
        queue_name="db",
    )

    await connection.connect()
    await db_worker_connection.connect()

    # grab auth token for passing to the workers
    token, _ = await get_auth_token(slack_team_id=body["team"]["id"])
    auth_header = {"Authorization": f"Bearer {token}"}

    message = json.dumps(
        {
            "comment": comment,
            "value": value,
            "customers": customers,
            "userId": user_id,
            "user_name": user_info.data.get("user").get("real_name"),
            "team": body["team"],
            "reporting_user": body["user"]["id"],
            "message_channel": output_channel,
            "message_ts": res["ts"],
            "message_link": message_link,
            "auth_header": auth_header,
            "type": "comment",
        }
    )

    await connection.publish(message=message, routing_key="")
    await db_worker_connection.publish(message=message, routing_key="feedback")
    await connection.close()
    await db_worker_connection.close()
    logger.info(" [x] Sent %r" % json.dumps(json.loads(message), indent=4))

    # end rabbitmq
    #############


@slack_app.event("message")
async def handle_message():
    logger.info(body)


@slack_app.action("connect_google_sheets_button")
async def button_message(logger, body, ack, client, action):
    await ack("pressed button")
    # logger.info(
    #     f'user body of event message sent by button press: {body["user"]}')
    await client.chat_postMessage(
        channel=body["user"]["id"],
        text=f'thank you <@{body["user"]["username"]}> for connecting to google',
    )


@slack_app.action(f"{os.environ.get('ACTION_PREFIX')}_connection_vote")
async def handle_vote(logger, body, ack, client, action):
    await ack("pressed button")
    logger.info(
        f"body of event message sent by button press:\n\n{json.dumps(body, indent=4)}"
    )
    await log_vote("connection_vote", body["actions"][0]["value"], body["user"]["id"])
    await client.chat_postMessage(
        channel=body["user"]["id"],
        text=f'thank you <@{body["user"]["username"]}> for your vote',
    )


@slack_app.action(f"{os.environ.get('ACTION_PREFIX')}_connection_vote_other")
async def open_other_vote_modal(logger, body, ack, client, action):
    await ack("pressed button")

    try:
        result = await client.views_open(
            trigger_id=body["trigger_id"], view=other_vote()
        )
        # logger.info(result)

    except Exception as e:
        logger.error(f"Error publishing form modal: {e}")


@slack_app.view("handle_other_vote")
async def handle_other_vote(ack, say, body, logger, client):
    await ack()

    responses = body["view"]["state"]["values"]
    await log_vote(
        "connection_vote_other",
        responses["title"]["vote_input"]["value"],
        body["user"]["id"],
    )
    # logger.info(json.dumps(responses, indent=4))


# TODO: Move all handlers to this format for seperation of maintenance


@slack_app.event("app_home_opened")
async def app_home_opened_events(body, logger, client, event):
    await handle_app_home_opened_events(body, logger, client, event)


@app.post("/slack/events")
async def endpoint(req: Request):
    return await app_handler.handle(req)


@slack_app.event("app_uninstalled")
async def handle_app_uninstall_events(body, logger, ack):
    await ack()
    logger.info(body)
    token, _ = await get_auth_token(slack_team_id=body["team_id"])
    auth_header = {"Authorization": f"Bearer {token}"}
    ent = requests.get(
        f'http://db/enterprise?slack_team_id={body["team_id"]}', headers=auth_header
    )
    ent = ent.json()
    logger.info(f"enterprise: {ent}")
    removed_ent = requests.delete(
        f'http://db/enterprise/{ent["id"]}', headers=auth_header
    )
    flush_user_from_cache(team_id=body["team_id"])
    logger.info(f"removed enterprise. Resp: {removed_ent.json()}")


@slack_app.action("more_button")
async def handle_more_button(logger, body, ack, client, action):
    await ack()
    pass
