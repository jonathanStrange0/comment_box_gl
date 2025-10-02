import aiohttp
import json
import os
import random
import logging

from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("bert-base-nli-mean-tokens")


logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


def compute_scores(target: dict, comments: list):
    """
    Score a comment against a list of comments
    """
    result = []
    target_titles = [target["comment"]["title"]]
    comment_titles = [comment["comment"]["title"] for comment in comments]

    # only compute scores if there are comments to compare, otherwise return empty list
    if len(comment_titles) == 0:
        return result


    # compute embeddings
    target_embeddings = model.encode(target_titles, convert_to_tensor=True)
    comment_embeddings = model.encode(comment_titles, convert_to_tensor=True)

    # compute cosine-similarities
    cosine_scores = util.cos_sim(target_embeddings, comment_embeddings)

    # Output the pairs with their score
    for i in range(len(comment_titles)):
        result.append(
            {
                "score": float(cosine_scores[0][i]), # convert from tensor to float
                "target_id": target["id"],
                "comparison_id": comments[i]["id"],
            }
        )
    logging.info(f'result: {json.dumps(result, indent=4)}')
    logging.info(f"Computed scores for {len(result)} comments")

    # filtered_scores = list(filter(lambda score: score["score"] >= threshold, result))

    return result
