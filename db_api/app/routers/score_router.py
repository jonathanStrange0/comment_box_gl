from app.database.models.user import UserTable
from app.database.models.comment_score import CommentScoreTable
from app.routers.errors.error_messages import (
    http_parameter_exception,
    http_not_found_exception,
)
from app.schemas.db_schema import CommentScore
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import RedirectResponse
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception

import json
import uuid
from datetime import datetime
import os
from dotenv import load_dotenv
import logging
import aiohttp

# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
# logging.basicConfig(filename = current_filename + '.log', level=logging.DEBUG)
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

load_dotenv()

router = APIRouter()

@router.post("/score")
async def create(scores: list[CommentScore], request: Request, auth_id: str = Depends(authz)) -> dict:
    """This function creates a new score pair between two comments and stores them in the CommentScoreTable

    Args:
        request (Request): _description_
        auth_id (str, optional): _description_. Defaults to Depends(authz).

    Returns:
        dict: _description_
    """

    # check for parameters
    if not auth_id:
        raise http_auth_exception()

    # begin authz

    if not request.headers.get("Authorization"):
        raise http_auth_exception()
    # end authz

    # instantiate comment table class
    comment_score_table = CommentScoreTable()
    try:
        # get all comments for this enterprise:
        # create comment score
        score_list = []
        result_list = []
        for score in scores:
            # create comment score
            comment_score = comment_score_table.DynamicClass(
                id=uuid.uuid4().hex,
                targetId=score.target_id,
                comparisonId=score.comparison_id,
                score=score.score,
                enterpriseId=auth_id,
                createdAt=datetime.now(),
                updatedAt=datetime.now(),
            )
            score_list.append(comment_score)
            result = comment_score.__dict__.copy()
            result_list.append(result)  
            # insert comment score into db
        comment_score_table.add_bulk(score_list)
    except Exception as e:
        logging.error(e)
        raise HTTPException(status_code=500, detail="Internal Server Error While Saving Comment Scores", )

    return result_list

@router.get("/score")
async def read_all(request: Request, auth_id: str = Depends(authz)) -> list:
    raise HTTPException(status_code=501, detail="Not Implemented", )

@router.get("/score/{score_id}")
async def read(score_id: str, request: Request, auth_id: str = Depends(authz)) -> dict:
    raise HTTPException(status_code=501, detail="Not Implemented", )

@router.put("/score/{score_id}")
async def update(score_id: str, request: Request, auth_id: str = Depends(authz)) -> dict:
    raise HTTPException(status_code=501, detail="Not Implemented", )

@router.delete("/score/{score_id}")
async def delete(score_id: str, request: Request, auth_id: str = Depends(authz)) -> dict:
    raise HTTPException(status_code=501, detail="Not Implemented", ) 