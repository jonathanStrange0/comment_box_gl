from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
import os

# TODO: add a summary of the feedback submitted


def user_feedback_response(
    title: str,
    similar_requests: int,
    first_request: datetime,
    estimated_arr: float,
    avg_arr: float,
    customers: list,
    target_url: str,
):
    return [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "Feedback Submitted!",
                "emoji": True,
            },
        },
        {
			"type": "divider"
		},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": "*Title*"},
                {"type": "plain_text", "text": f"{title}"},
            ],
        },
        {
			"type": "divider"
		},
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Number of Similar Requests:*\n\t\t{similar_requests}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*First Request Submitted:*\n\t{first_request}",
                },
            ],
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Estimated ARR:*\n\t${estimated_arr}"},
                {
                    "type": "mrkdwn",
                    "text": f"*Average ARR per Customer:*\n\t${avg_arr}",
                },
            ],
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Which Customers are interested?*\n{', '.join(customers)}",
                }
            ],
        },
        {
			"type": "divider"
		},
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"<{target_url}|View Feedback>"},
        },
    ]
