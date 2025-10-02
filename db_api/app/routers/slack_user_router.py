from app.database.models.slack_auth import SlackUserTable
from app.database.models.user import UserTable
from app.routers.errors.error_messages import (
    http_parameter_exception,
    http_not_found_exception,
    http_already_exists_exception,
    http_error_exception,
)

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import SlackUser
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception
import json
import uuid
from datetime import datetime
import os
import logging
from dotenv import load_dotenv

# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
# logging.basicConfig(filename = current_filename + '.log', level=logging.DEBUG)
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


load_dotenv()


router = APIRouter()

# TODO: add try/catch logic
# TODO: return correct status codes

logging.debug("slack_user_router.py")

@router.get("/slack_user")
def read(
    id: str = None,
    slack_user_id: str = None,
    user_id: str = None,
    authz_id: str = Depends(authz),
):
    """
    Read from database
    """

    logging.debug(f'authz_id: {authz_id}')

    # check for parameters
    if not id and not slack_user_id and not user_id:
        raise http_parameter_exception(parameter="id or slack_user_id, or user_id")
    if not authz_id:
        logging.debug("authz_id is None")
        raise http_auth_exception()

    # get slack user info from db
    slack_user_table = SlackUserTable()
    slack_user = None
    if id:
        slack_user = slack_user_table.find(id=id)
    elif slack_user_id:
        slack_user = slack_user_table.find(slackUserId=slack_user_id)
    elif user_id:
        slack_user = slack_user_table.find(userId=user_id)
    else:
        raise http_parameter_exception(parameter="id or slack_user_id")

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=slack_user[0].userId) if slack_user else None
    # check authz
    if user and user[0].enterpriseId != authz_id:
        raise http_auth_exception()
    # end authz

    # return slack user
    if slack_user:
        return slack_user[0].__dict__
    else:
        raise http_not_found_exception(resource="slack_user")


@router.post("/slack_user")
def create(slack_user: SlackUser, authz_id: str = Depends(authz)):
    # TODO: we need to make sure this only creates a single auth file. We don't need more than one per user!

    # check for parameters
    if not slack_user:
        raise http_parameter_exception(parameter="slack_user")
    if not authz_id:
        raise http_auth_exception()

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=slack_user.userId)
    # check authz
    if user and user[0].enterpriseId != authz_id:
        raise http_auth_exception()
    # end authz

    # check if slack user already exists
    slack_user_table = SlackUserTable()
    existing_slack_user = slack_user_table.find(slackUserId=slack_user.slackUserId)
    if existing_slack_user:
        raise http_already_exists_exception(
            resource=f"slack_user with slackUserId: {slack_user.slackUserId}. Try a PUT request to update the record."
        )

    # create slack user
    new_slack_user = slack_user_table.DynamicClass(
        id=uuid.uuid4().hex,
        authObject=slack_user.authObject,
        teamId=slack_user.teamId,
        teamName=slack_user.teamName,
        botId=slack_user.botId,
        botUserId=slack_user.botUserId,
        accessToken=slack_user.accessToken,
        slackUserId=slack_user.slackUserId,
        userId=slack_user.userId,
        outputChannel=slack_user.outputChannel,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow(),
    )

    # make a copy of the slack user
    new_slack_user_copy = new_slack_user.__dict__.copy()

    try:
        # add new slack user to db
        slack_user_table.add(new_slack_user)
    except Exception as e:
        raise http_error_exception(error=e)
    # return new slack user
    return new_slack_user_copy


@router.put("/slack_user/{id}")
def update_record(id: str, slack_user: SlackUser, authz_id: str = Depends(authz)):
    # check if slack user already exists
    slack_user_table = SlackUserTable()
    existing_slack_user = slack_user_table.find(id=id)
    if existing_slack_user:
        # begin authz
        # get user info from db
        user_table = UserTable()
        user = user_table.find(id=slack_user.userId)
        # check authz
        if user and user[0].enterpriseId != authz_id:
            raise http_auth_exception()
        # end authz

        # update slack user
        existing_slack_user = existing_slack_user.pop()
        for key in slack_user.dict(exclude_unset=True):
            if key != "id":
                setattr(existing_slack_user, key, getattr(slack_user, key))

        # make a copy of the slack user
        existing_slack_user_copy = existing_slack_user.__dict__.copy()

        # update slack user in db
        try:
            slack_user_table.update(existing_slack_user)
        except Exception as e:
            raise http_error_exception(error=e)
        # return updated slack user
        return existing_slack_user_copy
    else:
        raise http_not_found_exception(resource="slack_user")


@router.delete("/slack_user/{id}")
def delete_record(id: str, authz_id: str = Depends(authz)):
    # check for parameters
    if not id:
        raise http_parameter_exception(parameter="id")
    if not authz_id:
        raise http_auth_exception()

    # get slack user info from db
    slack_user_table = SlackUserTable()
    slack_user = slack_user_table.find(id=id)
    if slack_user:
        # begin authz
        # get user info from db
        user_table = UserTable()
        user = user_table.find(id=slack_user[0].userId)
        # check authz
        if user and user[0].enterpriseId != authz_id:
            raise http_auth_exception()
        # end authz

        # delete slack user from db

        try:
            slack_user_table.delete(slack_user[0])
        except Exception as e:
            raise http_error_exception(error=e)
        # return success
        return {
            "success": True,
            "message": f"SlackUser object {id} deleted successfully",
        }
    else:
        raise http_not_found_exception(resource=f"slack_user with id: {id}")
