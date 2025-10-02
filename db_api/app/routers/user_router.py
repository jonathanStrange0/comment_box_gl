from app.database.models.user import UserTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception, http_already_exists_exception, http_error_exception

from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import User
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception


import sqlalchemy as db
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select, text, delete, and_, update, literal_column
from datetime import datetime
import uuid
import os
import logging
import json
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

router = APIRouter()

# TODO: add try/catch logic
# TODO: return correct status codes


@router.get('/user')
async def read(user_id: str = None, email: str = None, authz_id: str = Depends(authz)):
    """
    > This function returns a user's information from the database if the user is authorized to do so

    :param user_id: str = None, authz_id: str = Depends(authz)
    :type user_id: str
    :param authz_id: str = Depends(authz)
    :type authz_id: str
    :return: The result of the query is being returned.
    """

    # instantiate user table class
    user_table = UserTable()

    # look up user id based on user id or email
    user = None
    if user_id:
        user = user_table.find(id=user_id)
    elif email:
        user = user_table.find(email=email)
    logging.info(f'user: {user}')
    # check if user exists
    if not user:
        raise http_not_found_exception(resource="user")
    user = user[0].__dict__

    # begin authz
    if user['enterpriseId'] != authz_id:
        return http_auth_exception()
    # end authz

    return user


@router.post('/user')
async def create(user: User, authz_id: str = Depends(authz)):
    """
    It creates a user in the database

    :param user: User = Depends(get_current_user)
    :type user: User
    :param authz_id: This is the enterpriseId of the user
    :type authz_id: str
    :return: The user object.
    """
    # TODO: we need to make sure this only creates a single auth file. We don't need more than one per user!
    # begin authz

    if user.enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # instantiating the user table class
    user_table = UserTable()

    # check if user already exists
    existing_user = user_table.find(email=user.email)
    # raise exception if user already exists
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User already exists")

    new_user = user_table.DynamicClass(
        id=uuid.uuid4().hex,
        name=user.name,
        email=user.email,
        emailVerified=user.emailVerified,
        image=user.image,
        admin=user.admin,
        enterpriseId=user.enterpriseId,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow(),
    )

    # hold onto the user object to return
    result = new_user.__dict__.copy()

    # add new user to the database
    user_table.add(new_user)

    return result


@router.put('/user/{id}')
async def update_record(id: str, user: User, authz_id: str = Depends(authz)):
    """
    > Update a user record in the database

    :param id: The id of the record to be updated
    :type id: str
    :param user: User - This is the model that we are using to update the record
    :type user: User
    :param authz_id: The id of the user who is making the request
    :type authz_id: str
    :return: The updated record.
    """

    # instantiating the user table class
    user_table = UserTable()

    # check if user already exists
    existing_user = user_table.find(id=id).pop()

    # begin authz
    if existing_user.enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # update the user with new  user data
    for key in user.dict(exclude_unset=True).keys():
        setattr(existing_user, key, getattr(user, key))

    # copy the user object to return
    result = existing_user.__dict__.copy()

    # update the updated user in the database
    user_table.update(existing_user)

    return result


@router.delete('/user/{id}')
async def delete_record(id: str, authz_id: str = Depends(authz)):
    """
    > This function deletes a user record from the database

    :param id: str - the id of the user to delete
    :type id: str
    :param authz_id: str = Depends(authz)
    :type authz_id: str
    :return: A string.
    """
    user_table = UserTable()

    user = user_table.find(id=id).pop()
    logging.info(f'user: {user.__dict__}')

    # begin authz

    if user.enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    user_table.delete(user)

    return f'User object {id} deleted successfully.'
