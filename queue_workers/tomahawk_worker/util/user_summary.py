import logging
import asyncio
import aiohttp
import json
import os
from rabbitmq_connection import RabbitMQConnection
from dotenv import load_dotenv
from itertools import chain
from datetime import datetime


load_dotenv()

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def publish_user_summary(user_data: dict, auth_token: str):
    message = json.dumps({"user_data": user_data, "token": auth_token, "type": "user"})
    logging.info(f"\n\npublishing user summary: {message}\n\n")
    # publish to slack worker
    connection = RabbitMQConnection(
        amqp_url=os.environ.get("RABBITMQ_URL"),
        exchange_name="slack",
        exchange_type="fanout",
        queue_name="slack",
    )
    await connection.connect()
    await connection.publish(message, routing_key="")
    await connection.close()


async def produce_user_summary(target: dict, detailed_scores: list) -> dict:
    # must return the following in a dict:
    # similar_requests: the number of requests that are similar to the current request based on similarity score (int)
    # first_request: the timestamp of the first request (datetime)
    # value: the value of the requests summed (float)
    #  average: the average value of the requests per request (value / similar_requests)
    # customers: list of all customers who have made the request (no duplicates) (list of strings)
    # example detailed_scores element:
    # {
    #     "value": 0.0,
    #     "customers": ["test"],
    #     "userId": "3f73a5e51dcb40dbad862eeb64c5b94b",
    #     "enterpriseId": "316dec1b0a18477dbd9068b3f667ba7a",
    #     "commentChannel": "C04RFE1N31D",
    #     "id": "7aef0130bfa34360bec2f4e7bab3fd58",
    #     "createdAt": "2023-05-24T10:55:55.802000",
    #     "comment": {"who": "test", "why": "test", "what": "test", "title": "test"},
    #     "updatedAt": "2023-05-24T10:55:55.802000",
    #     "commentUrl": "https://commentbox.slack.com/archives/C04RFE1N31D/p1684925752728949",
    #     "commentTS": "1684925752.728949",
    # }

    # TODO: The value amount is over inflated here becuase we're not removing requests from the same customers. We'll need to prune the list of customers to only include unique customers for the vlue to be accurate.

    # flatten the list of customers
    customers = list(
        set(chain(*([c["customers"] for c in detailed_scores] + [target["customers"]])))
    )

    dates = (
        [
            datetime.strptime(c["createdAt"], "%Y-%m-%dT%H:%M:%S.%f")
            for c in detailed_scores
        ]
        if len(detailed_scores) > 0
        else [datetime.strptime(target["createdAt"], "%Y-%m-%dT%H:%M:%S.%f")]
    )
    dates.sort()

    user_summary = {
        "feedback_title": target["comment"]["title"],
        "similar_requests": 0,
        "first_request": None,
        "value": 0.0,
        "average": 0.0,
        "customers": [],
        "target_url": "",
    }

    user_summary["similar_requests"] = len(detailed_scores) + 1
    user_summary["first_request"] = dates[0].strftime("%b %d %Y")
    user_summary["customers"] = customers
    for score in detailed_scores:
        user_summary["value"] += score["value"]
    user_summary["value"] = round(user_summary["value"] + target["value"], 2)
    user_summary["average"] = round(
        user_summary["value"] / user_summary["similar_requests"], 2
    )
    user_summary["target_url"] = target["commentUrl"]

    return user_summary
