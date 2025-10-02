import logging
import os
from dotenv import load_dotenv
load_dotenv()
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")
from dotenv import load_dotenv

load_dotenv()


def app_home_view(user_id: str):

    # logging.info(f'{os.environ.get("NGROK_HOST")}/google/user/{user_id}/auth')
    return {
        "type": "home",
        "callback_id": "home_view",

        # body of the view
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Welcome to Comment Box * :tada:"
                }
            },
            {
                "type": "divider"
            },

            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Some faq/onboarding info"
                }
            },
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "Connections",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": ":chart_with_upwards_trend: *Google Sheets*\nConnect your Google account to use the Sheets integration"
                },

                "accessory": {
                    "type": "button",
                    "style": "primary",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "Connect Google Sheets"
                    },
                    "url": f'{os.environ.get("NGROK_HOST")}/google/user/{user_id}/auth',
                    "value": "google_sheets",
                    "action_id": "connect_google_sheets_button",
                },
            },
            {
                "type": "divider"
            },
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "Vote on our next connections",
                    "emoji": True
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Jira*\nProject management by Atlassian"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "Jira"
                    },
                    "value": "jira",
                    "action_id": f"{os.environ.get('ACTION_PREFIX')}_connection_vote",
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Product Board*\nProduct Management Suite"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "Product Board"
                    },
                    "value": "product_board",
                    "action_id": f"{os.environ.get('ACTION_PREFIX')}_connection_vote",
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*ZenDesk*\nHelp Desk Solution"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "ZenDesk"
                    },
                    "value": "zendesk",
                    "action_id": f"{os.environ.get('ACTION_PREFIX')}_connection_vote",
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Zoom*\nVideo Conferencing"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "Zoom"
                    },
                    "value": "zoom",
                    "action_id": f"{os.environ.get('ACTION_PREFIX')}_connection_vote",
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "*Other*\nDon\'t see what you\'re looking for? Tell us!"
                },
                "accessory": {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "emoji": True,
                        "text": "Other"
                    },
                    "value": "other",
                    "action_id": f"{os.environ.get('ACTION_PREFIX')}_connection_vote_other",
                }
            },
            {
                "type": "divider"
            },
        ]
    }
