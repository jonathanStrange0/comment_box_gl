from app.routers.errors.error_messages import (
    http_parameter_exception,
    http_not_found_exception,
    http_already_exists_exception,
    http_error_exception,
)
from app.database.models.user import UserTable
from app.database.models.enterprise import EnterpriseTable
from app.database.models.slack_auth import SlackUserTable


from fastapi import APIRouter, Request, status
import requests
import json
import os
import secrets
import logging
from dotenv import load_dotenv
from datetime import datetime, timedelta
from typing import Union
from jose import JWTError, jwt

from app.schemas.db_schema import TokenData, Token

logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

load_dotenv()


router = APIRouter()


def create_access_token(
    data: dict, expires_delta: Union[timedelta, None] = None, secret: str = None
):
    """
    It takes a dictionary of data, an optional expiration time, and an optional secret key, and returns
    a JWT

    :param data: The data to be encoded
    :type data: dict
    :param expires_delta: This is the time after which the token will expire
    :type expires_delta: Union[timedelta, None]
    :param secret: The secret key used to encrypt the JWT
    :type secret: str
    :return: A JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # expires in 12 hours by default.
        expire = datetime.utcnow() + timedelta(minmutes=43_200)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, secret, algorithm=os.environ.get("ENCRYPTION_ALGORITHM")
    )
    return encoded_jwt


@router.post("/token", response_model=Token)
async def generate_jwt(ids: TokenData):

    # TODO: Review the concept of enterprise level security. ie. should we have the keys at the user level instead of enterprise level?
    # retrieve enterprise Id
    # logging.info(f'token data:  {ids}')

    """
    this function takes in an object with the following properties:
    {enterprise_id: str = None,
    team_id: str = None,
    user_id: str = None,}
    these are used to generate a JWT token, all three of these properties are optional, but at least one must be provided.
    the return value is an object with the structure:
    {'access_token': <jwt_token>, 'token_type': 'bearer'}.
    """
    # declare variables
    ent_id = ""

    # check for parameters
    if not ids.enterprise_id and not ids.team_id and not ids.user_id:
        raise http_parameter_exception(parameter="enterprise_id or team_id or user_id")

    # get enterprise table
    if ids.enterprise_id:
        enterprise_table = EnterpriseTable()
        ent_id = ids.enterprise_id

    else:
        if ids.user_id:
            if len(ids.user_id) == 32:
                user_table = UserTable()
                user = user_table.find(id=ids.user_id)
                if not user:
                    raise http_not_found_exception(
                        parameter="user_id", value=ids.user_id
                    )
                ent_id = user[0].enterpriseId

            else:
                # this is a slack user id
                # get slack user table
                slack_user_table = SlackUserTable()
                # get slack user
                slack_user = slack_user_table.find(slackUserId=ids.user_id)
                if not slack_user:
                    raise http_not_found_exception(
                        parameter="user_id", value=ids.user_id
                    )
                # get user table
                user_table = UserTable()
                # get user
                user = user_table.find(id=slack_user[0].userId)
                if not user:
                    raise http_not_found_exception(
                        parameter="user_id", value=ids.user_id
                    )
                ent_id = user[0].enterpriseId

        else:
            # this is a slack team id
            # get enterprise table
            enterprise_table = EnterpriseTable()
            # get enterprise
            enterprise = enterprise_table.find(SlackTeamId=ids.team_id)
            # logging.info(f'enterprise: {enterprise}')
            if not enterprise:
                raise http_not_found_exception(resource=f"team_id: {ids.team_id}")
            # get enterprise id
            ent_id = enterprise[0].id

    # generate token
    access_token_expires_minutes = timedelta(
        minutes=int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES"))
    )
    token = create_access_token(
        {"sub": f"ent.{ent_id}"},
        expires_delta=access_token_expires_minutes,
        secret=os.environ.get("TOKEN_SECRET"),
    )
    logging.info(
        f'results,  {{"access_token": {token}, "token_type": "bearer", "enterprise_id": {ent_id}}}',
    )

    return {"access_token": token, "token_type": "bearer", "enterprise_id": ent_id}
