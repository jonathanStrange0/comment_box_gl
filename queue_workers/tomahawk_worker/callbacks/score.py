import aiohttp
import json
import os
import random
import logging

from util.score_comments import compute_scores
from util.save_scores import save_comment_scores
from util.share_scores import share_comment_scores
from util.user_summary import publish_user_summary, produce_user_summary

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

threshold = 0.8


async def score_comment(message):
    """
    Post a message to a slack channel
    this function will only ever be called as a way to communicate that something has been done for the related comment. Therefore, we can assume that the bearer token will be passed in the message.
    """
    # This is an asynchronous function called `score_comment` that takes in a message as an argument.
    # The function sends a GET request to a database to retrieve comments, filters out the target
    # comment based on its ID, computes scores for the target comment against the other comments,
    # filters the scores based on a threshold, saves the scores, produces a user summary, shares the
    # scores with Slack, publishes the user summary, and logs the summary. The function uses the
    # `aiohttp` library for asynchronous HTTP requests and several utility functions from other
    # modules.
    comments = []
    target = {}
    async with aiohttp.ClientSession() as session:
        message = json.loads(message)
        logging.info(f"message: {json.dumps(message, indent=4)}")
        auth_header = {"Authorization": message.get("token")}
        async with session.get(
            f"http://db/comment",
            headers=auth_header,
        ) as comments_res:
            comments = await comments_res.json()
            target = list(
                filter(lambda comment: comment["id"] == message["comment_id"], comments)
            )
            target = target.pop() if len(target) else None
            comments = list(
                filter(lambda comment: comment["id"] != message["comment_id"], comments)
            )

            # logging.info(f"comments response: {json.dumps(comments, indent=4)}")

            # only score if there are comments to score against
            if len(comments) == 0:
                scores = []
            else:
                # score comment
                scores = compute_scores(target, comments)

            # filter scores
            scores = list(filter(lambda score: score["score"] >= threshold, scores))

            # save score
            # logging.info(f"score: {json.dumps(scores, indent=4)}")

            await save_comment_scores(scores=scores, auth_header=auth_header)

            # `detailed_scores` is a list comprehension that creates a new list of dictionaries. Each
            # dictionary in the new list contains all the key-value pairs from a dictionary in `scores`
            # and all the key-value pairs from a dictionary in `comments` where the `id` of the comment
            # in `comments` matches the `comparison_id` in the dictionary in `scores`. This creates a
            # list of dictionaries that contain detailed information about the scores for the target
            # comment, including the text of the comment being compared to the target comment.
            detailed_scores = [
                {**s, **c}
                for s in scores
                for c in comments
                if c["id"] == s["comparison_id"]
            ] # =[] if len(scores) == 0 

            # produce user summary
            summary = await produce_user_summary(
                target=target, detailed_scores=detailed_scores
            )

            # share scores with slack
            await share_comment_scores(
                target=target,
                scores=detailed_scores,
                auth_token=message.get("token"),
                summary=summary,
            )

            logging.info(f"summary: {json.dumps(summary, indent=4)}")
            # publish user summary
            await publish_user_summary(
                user_data={
                    "slack_user_id": message.get("slack_user_id"),
                    "slack_team_id": message.get("slack_team_id"),
                    "user_summary": summary,
                },
                auth_token=message.get("token"),
            )
