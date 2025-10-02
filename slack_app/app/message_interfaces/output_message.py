from datetime import datetime
from dotenv import load_dotenv
import locale

load_dotenv()
import os

locale.setlocale(locale.LC_ALL, "en_US.UTF-8")


def output_message(title, description, customers, value, reporter, link, user_id):

    value = locale.currency(value, grouping=True) if value else "N/A"

    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*Feedback Received*\nSummary: {title}",
            },
        },
        {
            "type": "section",
            "fields": [
                {
                    "type": "mrkdwn",
                    "text": f"*Customers Effected:*\n{', '.join(customers)}",
                },
                {
                    "type": "mrkdwn",
                    "text": f"*Value Impact:*\n{value} ARR",
                },
                {"type": "mrkdwn", "text": f"*Reporter:*\n*<@{reporter}>*"},
                {
                    "type": "mrkdwn",
                    "text": f"*When:*\n{datetime.utcnow().strftime('%b %d %Y')}",
                },
            ],
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Description*:\n{description}"},
        },
        # {
        #     "type": "section",
        #     "text": {
        #         "type": "mrkdwn",
        #         "text": f"*Tracking Link*:\n<{link}|Go To Google Sheets>" if link != "Google Auth Not Configured" else f"*Tracking Link (Not Available)*:\n<{os.environ.get('NGROK_HOST')}/google/user/{user_id}/auth|Connect Your Google Account>"
        #     }
        # }
    ]
