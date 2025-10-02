import json


def other_vote():

    return {
        "title": {
            "type": "plain_text",
            "text": "Suggest an Integration"
        },
        "submit": {
            "type": "plain_text",
            "text": "Submit"
        },
        "blocks": [
            {
                "type": "input",
                "block_id": "title",
                        "element": {
                            "type": "plain_text_input",
                            "action_id": "vote_input",
                            "placeholder": {
                                    "type": "plain_text",
                                    "text": "Connect with what?"
                            }
                        },
                "label": {
                            "type": "plain_text",
                            "text": "Application Name"
                        },
            },

        ],
        "type": "modal",
        "callback_id": "handle_other_vote"
    }
