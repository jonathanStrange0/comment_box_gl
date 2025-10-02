from fastapi import APIRouter, Request, Depends, HTTPException, status
import logging, json
import aiohttp
import locale
from app.schemas.object_schema import Message, ScoreMessage, UserMessage
from app.message_interfaces.user_feedback_response import user_feedback_response

router = APIRouter()

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

locale.setlocale(locale.LC_ALL, "en_US.UTF-8")


@router.post("/post_message")
async def post_message(message: Message):
    slack_body = None
    params = None
    body = message.dict()
    # logging.info(f"body: {json.dumps(body, indent=4)}")
    token = message.token
    # begin authz
    # TODO: Make this beefier
    if not message.token:
        raise http_auth_exception()
    # end authz

    auth_header = {"Authorization": f"Bearer {token}"} if token else None
    thread_message = None
    # check for 424 status in message about google
    if message.sheets_res:
        if message.sheets_res["status"] == 424:
            thread_message = "Please Connect an Output Channel Account To Track Your Feedback Outside of Slack"
        else:
            thread_message = f'You may track your feedback with this link: <{message.sheets_res["url"]} | Feedback>'
        slack_body = {
            "channel": message.message_channel,
            "thread_ts": message.message_ts,
            "text": thread_message,
            "unfurl_links": "false",
        }
        params = {"team_id": message.team["id"]}

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"http://db/slack_auth",
            params=params,
            headers=auth_header,
        ) as auth_res:
            res = await auth_res.json()
            # logging.info(f"slack db response: {res}")
            if auth_res.status == 200:
                # post message to slack channel
                async with session.post(
                    "https://slack.com/api/chat.postMessage",
                    json=slack_body,
                    headers={"Authorization": f'Bearer {res["accessToken"]}'},
                ) as slack_res:
                    # logging.info(f"slack response: {await slack_res.json()}")
                    return await slack_res.json()


@router.post("/post_message/scores")
async def post_scores(score_message: ScoreMessage):
    slack_body = None
    params = None

    # this is a comment score message
    # TODO: Make this more robust
    body = score_message.dict()
    logging.info(f"body: {json.dumps(body.get('target'), indent=4)}")
    token = score_message.token
    auth_header = {"Authorization": f"{token}"} if token else None

    sorted_scores = sorted(score_message.scores, key=lambda k: k["score"], reverse=True)

    text = [
        f"<{score.get('commentUrl')} | {score['comment']['title']}>"
        for score in sorted_scores
    ]

    display_text = f"•{text[0]}\n•" + "\n•".join(text[1:5]) if len(text) > 0 else ""

    summary_values = score_message.summary

    summary = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "Feedback Summary",
                "emoji": True,
            },
        },
        {"type": "divider"},
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Number of Similar Requests:* {summary_values['similar_requests']}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*First Request Submitted:* {summary_values['first_request']}",
                },
            ],
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Estimated ARR:* {locale.currency(summary_values['value'], grouping=True)}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Average ARR per Customer:* {locale.currency(summary_values['average'], grouping=True)}",
                },
            ],
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Which Customers are interested?*\n{', '.join(summary_values['customers'])}",
                }
            ],
        },
        {"type": "divider"},
    ]

    if len(display_text) == 0:
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "Feedback Summary",
                    "emoji": True,
                },
            },
            {"type": "divider"},
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "There are no other comments similar to this one yet",
                },
            },
        ]
    else:
        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Other Comments Similar to This One:",
                },
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": display_text,
                },
            },
        ]

    # TODO: This button should present a screen with all the comments similar to this one.
    button_block = [
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "More", "emoji": True},
                    "url": "https://commentbox.app",
                    "action_id": "more_button",
                },
            ],
        }
    ]

    blocks = summary + blocks if len(sorted_scores) > 0 else blocks
    blocks = blocks + button_block if len(sorted_scores) > 5 else blocks

    slack_body = {
        "channel": score_message.target.get("commentChannel"),
        "thread_ts": score_message.target.get("commentTS"),
        "blocks": json.dumps(blocks),
        "unfurl_links": "false",
        "unfurl_media": "false",
    }
    params = {"enterprise_id": score_message.target.get("enterpriseId")}

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"http://db/slack_auth",
            params=params,
            headers=auth_header,
        ) as auth_res:
            res = await auth_res.json()
            # logging.info(f"slack db response: {res}")
            if auth_res.status == 200:
                # post message to slack channel
                async with session.post(
                    "https://slack.com/api/chat.postMessage",
                    json=slack_body,
                    headers={"Authorization": f'Bearer {res["accessToken"]}'},
                ) as slack_res:
                    logging.info(f"slack response: {await slack_res.json()}")
                    return await slack_res.json()


@router.post("/post_message/user")
async def post_scores(user_message: UserMessage):
    slack_body = None
    params = None

    # this is a comment score message
    body = user_message.dict()
    logging.info(f"body: {json.dumps(body, indent=4)}")
    token = user_message.token
    auth_header = {"Authorization": f"{token}"} if token else None

    user_summary = user_message.user_data.get("user_summary")
    slack_body = {
        "channel": user_message.user_data.get("slack_user_id"),
        "text": "this is a test message - should be sent to a user",
        "blocks": json.dumps(
            user_feedback_response(
                title=user_summary.get("feedback_title"),
                similar_requests=user_summary.get("similar_requests"),
                first_request=user_summary.get("first_request"),
                estimated_arr=user_summary.get("value"),
                avg_arr=user_summary.get("average"),
                customers=user_summary.get("customers"),
                target_url=user_summary.get("target_url"),
            )
        ),
        "unfurl_links": "false",
    }
    params = {"team_id": user_message.user_data.get("slack_team_id")}

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"http://db/slack_auth",
            params=params,
            headers=auth_header,
        ) as auth_res:
            res = await auth_res.json()
            logging.info(f"slack db response: {res}")
            if auth_res.status == 200:
                # post message to slack channel
                async with session.post(
                    "https://slack.com/api/chat.postMessage",
                    json=slack_body,
                    headers={"Authorization": f'Bearer {res["accessToken"]}'},
                ) as slack_res:
                    logging.info(f"slack response: {await slack_res.json()}")
                    return await slack_res.json()


def http_auth_exception():
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"Authorization": "Bearer"},
    )
