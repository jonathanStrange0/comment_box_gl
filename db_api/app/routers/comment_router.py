from app.database.models.user import UserTable
from app.database.models.comment import CommentTable
from app.routers.errors.error_messages import (
    http_parameter_exception,
    http_not_found_exception,
)

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import Comment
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

# TODO: add try/catch logic
# TODO: return correct status codes


@router.get("/comment")
async def read_all(request: Request, auth_id: str = Depends(authz)) -> list:
    """
    > This function returns all comments for a user, but only if the user is in the same enterprise as
    the authenticated user

    :param user_id: the id of the user whose comments we want to read
    :type user_id: str
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: A list of dictionaries.
    """
    # check for parameters
    if not auth_id:
        raise http_auth_exception()

    # begin authz

    if not request.headers.get("Authorization"):
        raise http_auth_exception()
    # end authz

    # get comments from db
    # instantiate comment table class
    comment_table = CommentTable()
    # get all comments for this enterprise:
    logging.info(f"auth_id: {auth_id}")
    comments = comment_table.find(enterpriseId=auth_id)

    # return comments
    return [comment.__dict__ for comment in comments]


@router.get("/comment/user/{user_id}")
async def read_by_user(user_id: str, auth_id: str = Depends(authz)) -> list:
    """
    > This function returns all comments for a user, but only if the user is in the same enterprise as
    the authenticated user

    :param user_id: the id of the user whose comments we want to read
    :type user_id: str
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: A list of dictionaries.
    """
    # check for parameters
    if not user_id:
        raise http_parameter_exception(parameter="user_id")
    if not auth_id:
        raise http_auth_exception()

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=user_id)
    logging.info(f"user: {user}")
    user = user.pop().__dict__ if user else None

    if user and user["enterpriseId"] != auth_id:
        raise http_auth_exception()
    # end authz

    # get comments from db
    # instantiate comment table class
    comment_table = CommentTable()
    # get all comments for user
    comments = comment_table.find(userId=user_id)

    # return comments
    return [comment.__dict__ for comment in comments]


@router.get("/comment/{id}")
async def read(id: str, auth_id: str = Depends(authz)):
    """
    > The function `read` takes an `id` and an `auth_id` as arguments, and returns a comment from the
    database if the `auth_id` matches the `enterpriseId` of the user who created the comment

    :param id: the id of the comment to be read
    :type id: str
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: A comment
    """

    # check for parameters
    if not id:
        raise http_parameter_exception(parameter="id")
    if not auth_id:
        raise http_auth_exception()

    # get comment from db
    # instantiate comment table class
    comment_table = CommentTable()
    # get comment
    comment = comment_table.find(id=id)
    comment = comment.pop().__dict__ if comment else None

    # raise not found exception if comment is None
    if not comment:
        raise http_not_found_exception(resource=f"Comment with id: {id}")

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=comment["userId"])
    user = user.pop().__dict__ if user else None
    # raise auth exception if user is None or if user's enterpriseId does not match auth_id
    if user and user["enterpriseId"] != auth_id:
        raise http_auth_exception()
    # end authz

    # return comment
    return comment


@router.post("/comment")
async def create(comment: Comment, request: Request, auth_id: str = Depends(authz)):
    """
    The function creates a comment in the database.

    :param comment: Comment - this is the comment object that is passed in from the client
    :type comment: Comment
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: The comment that was just created.
    """

    logging.info(f"comment: {comment}")

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=comment.userId)
    user = user.pop().__dict__ if user else None
    # raise auth exception if user is None or if user's enterpriseId does not match auth_id
    if user and user["enterpriseId"] != auth_id:
        raise http_auth_exception()
    # end authz

    # create comment in db
    # instantiate comment table class
    comment_table = CommentTable()
    # create comment
    new_comment = comment_table.DynamicClass(
        id=uuid.uuid4().hex,
        comment=comment.comment,
        value=comment.value if comment.value else 0, # TODO: this value will impact calculated average values later on. must fix.
        userId=comment.userId,
        enterpriseId=auth_id,
        customers=comment.customers,
        commentTS=comment.commentTS,
        commentChannel=comment.commentChannel,
        commentUrl=comment.commentUrl,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow(),
    )
    # hold on to the comment we just created
    
    result = new_comment.__dict__.copy()
    # save comment
    comment_table.add(new_comment)

    # TODO Dispatch a call to  initiate scoring of this comment against others from this enterprise.
    logging.info(f"result: {result}")
    async with aiohttp.ClientSession() as session:
        slack_user = None
        async with session.get(
            f"http://db/slack_user",
            params={
                "user_id": result.get("userId"),
            },
            headers={"Authorization": request.headers.get("Authorization")},
        ) as slack_user_res:
            slack_user = await slack_user_res.json()
            logging.info(f"comments response: {slack_user}")
        async with session.post(
            f"http://ml/score",
            json={
                "comment_id": result.get("id"),
                "slack_user": slack_user,
            },
            headers={"Authorization": request.headers.get("Authorization")},
        ) as comments_res:
            comments = await comments_res.json()
            logging.info(f"comments response: {comments}")

    # return comment
    return result


@router.put("/comment/{id}")
async def update_record(id: str, comment: Comment, auth_id: str = Depends(authz)):
    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=comment.userId)
    user = user.pop().__dict__ if user else None
    # raise auth exception if user is None or if user's enterpriseId does not match auth_id
    if user and user["enterpriseId"] != auth_id:
        raise http_auth_exception()
    # end authz

    # check for existing record
    comment_table = CommentTable()
    existing_comment = comment_table.find(id=id)
    existing_comment = existing_comment.pop() if existing_comment else None
    if not existing_comment:
        raise http_not_found_exception(resource=f"Comment with id: {id}")

    # update record
    for key in comment.dict(exclude_unset=True).keys():
        setattr(existing_comment, key, getattr(comment, key))

    # copy the updated record
    result = existing_comment.__dict__.copy()

    # save the updated record
    comment_table.update(existing_comment)

    # return the updated record
    return result


@router.delete("/comment/{id}")
async def delete_record(id: str, auth_id: str = Depends(authz)):
    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=id)
    user = user.pop().__dict__ if user else None
    # raise auth exception if user is None or if user's enterpriseId does not match auth_id
    if user and user["enterpriseId"] != auth_id:
        raise http_auth_exception()
    # end authz

    # check for existing record
    comment_table = CommentTable()
    existing_comment = comment_table.find(id=id)
    existing_comment = existing_comment.pop() if existing_comment else None
    if not existing_comment:
        raise http_not_found_exception(resource=f"Comment with id: {id}")

    # delete record
    comment_table.delete(existing_comment)

    return f"Comment object {id} deleted successfully."
