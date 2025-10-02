import aiohttp
import json
import os
import random
import logging

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

threshold = 0.8 #TODO: Get this from the database per enterprise

async def save_comment_scores(scores: list, auth_header: dict):
    """
    Save a score to the database
    """

    #only save scores if there are scores to save
    if len(scores) == 0:
        return

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"http://db/score",
                json=scores,
                headers=auth_header,
            ) as res:
                resp = await res.json()
                logging.info(f"score response: {json.dumps(resp, indent=4)}")
    except Exception as e:
        logging.error(f"Error saving scores: {e}")
        return
    # LOG: saving scores to db for comment: {comment_id}
