import json


def feedback_modal(user_id: str = None, customer_list: list = []):

    customer_options = list(map(lambda x: {
        "text": {
            "type": "plain_text",
            "text": x['company']['name'],
            "emoji": True
        },
        "value": str(x['id'])
    }, customer_list))

    return {
        "title": {
            "type": "plain_text",
            "text": "Submit Product Feedback"
        },
        "submit": {
            "type": "plain_text",
            "text": "Submit"
        },
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f'*Hi <@{user_id}>!* Please share your insight:'
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "input",
                "block_id": "title",
                        "element": {
                            "type": "plain_text_input",
                            "action_id": "title_input",
                            "placeholder": {
                                    "type": "plain_text",
                                    "text": "What Does our product Need?"
                            }
                        },
                "label": {
                            "type": "plain_text",
                            "text": "Feedback Title"
                        },
                #     "hint": {
                #                 "type": "plain_text",
                #                 # "text": "Hint text"
                #             }
            },

            {
                "type": "input",
                "block_id": "description",
                "element": {
                    "type": "plain_text_input",
                    "multiline": True,
                    "action_id": "description_input",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "What is the problem you are trying to solve?\n\n(Eg. As a user, I want to be able to do X so that I can do Y.) "
                    }
                },
                "label": {
                    "type": "plain_text",
                            "text": "Description",
                            "emoji": True,
                }
            },
            # {
            #     "type": "input",
            #     "block_id": "input_1",
            #             "element": {
            #                 "type": "plain_text_input",
            #                 "action_id": "user_input_1",
            #                 "placeholder": {
            #                         "type": "plain_text",
            #                         "text": "User"
            #                 }
            #             },
            #     "label": {
            #                 "type": "plain_text",
            #                 "text": "As a"
            #             },
            # },
            # {
            #     "type": "input",
            #     "block_id": "input_2",
            #             "element": {
            #                 "type": "plain_text_input",
            #                 "action_id": "user_input_2",
            #                 "placeholder": {
            #                         "type": "plain_text",
            #                         "text": "Save my filter settings"
            #                 }
            #             },
            #     "label": {
            #                 "type": "plain_text",
            #                 "text": "I want to"
            #             },
            # },
            # {
            #     "type": "input",
            #     "block_id": "input_3",
            #             "element": {
            #                 "type": "plain_text_input",
            #                 "action_id": "user_input_3",
            #                 "placeholder": {
            #                         "type": "plain_text",
            #                         "text": "More easily access data related to me"
            #                 }
            #             },
            #     "label": {
            #                 "type": "plain_text",
            #                 "text": "So I can"
            #             },
            # },
            {
                "type": "divider"
            },
            {
                "type": "input",
                "block_id": "customers",
                "optional": True,
                "element": {
                    "type": "plain_text_input",
                    "action_id": "customers_input",
                    "placeholder": {
                            "type": "plain_text",
                            "text": "Which customers are interested?"
                    }
                },
                "label": {
                    "type": "plain_text",
                            "text": ":heavy_dollar_sign: Customers"
                },
                "hint": {
                    "type": "plain_text",
                            "text": "Comma seperated list"
                }
            },
            {
                "type": "input",
                "block_id": "value",
                "optional": True,
                "element": {
                    "type": "plain_text_input",
                    "action_id": "value_input",
                    "placeholder": {
                            "type": "plain_text",
                            "text": "Revenue impact of building this feature?"
                    }
                },
                "label": {
                    "type": "plain_text",
                            "text": ":heavy_dollar_sign: Value"
                },
                "hint": {
                    "type": "plain_text",
                            "text": "Dollar Value Only"
                }
            },
            # {
            #     "type": "input",
            #     "block_id": "customers",
            #             "element": {
            #                 "type": "multi_static_select",
            #                 "placeholder": {
            #                         "type": "plain_text",
            #                         "text": "Select options",
            #                             "emoji": True
            #                 },
            #                 "options": customer_options,
            #                 "action_id": "customer-select-action"
            #             },
            #     "label": {
            #                 "type": "plain_text",
            #                 "text": ":heavy_dollar_sign: Customers",
            #                 "emoji": True
            #             }
            # }
        ],
        "type": "modal",
        "callback_id": "submit-feedback"
    }
