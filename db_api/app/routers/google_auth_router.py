from app.database.models.google_auth import GoogleAuthTable, GoogleUserTable
from app.database.models.user import UserTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception, http_already_exists_exception

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import GoogleUser, GoogleAuth
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception

import json
import sqlalchemy as db
import uuid
from datetime import datetime
import os
from dotenv import load_dotenv
import logging
# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
# logging.basicConfig(filename=current_filename + '.log', level=logging.DEBUG)
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

load_dotenv()


router = APIRouter()

# TODO: add try/catch logic


@router.get('/user/{user_id}/auth/google')
async def read_google_user(user_id: str, authz_id: str = Depends(authz)):
    """
        Read from database
    """

    google_user = None

    # begin authz
    user_table = UserTable()
    user = user_table.find(id=user_id)
    # check user for enterpriseId matching authz_id
    if user:
        user = user.pop()
        if user.enterpriseId != authz_id:
            raise http_auth_exception()
    else:
        raise http_not_found_exception(resource=f"user with id {user_id}")
    # end authz

    # find google user based on user_id
    google_user_table = GoogleUserTable()
    google_user = google_user_table.find(userId=user_id)
    if google_user:
        return google_user.pop().__dict__
    else:
        raise http_not_found_exception(
            resource=f"google user with user id {user_id}")


@ router.post('/user/{user_id}/auth/google')
async def create_google_user(user_id: str, google_user: GoogleUser, authz_id: str = Depends(authz)):
    # TODO: we need to make sure this only creates a single auth file. We don't need more than one per user!
    # logging.info(f'google user: {google_user}')

    # begin authz
    user_table = UserTable()
    user = user_table.find(id=user_id)
    # check user for enterpriseId matching authz_id
    if user:
        user = user.pop()
        if user.enterpriseId != authz_id:
            raise http_auth_exception()
    else:
        raise http_not_found_exception(resource=f"user with id {user_id}")
    # end authz

    # find google user based on user_id
    google_user_table = GoogleUserTable()
    existing_google_user = google_user_table.find(userId=user_id)
    if existing_google_user:
        # update record
        existing_google_user = existing_google_user.pop()
        for key in google_user.dict(exclude_unset=True).keys():
            if key != 'id':
                setattr(existing_google_user, key, getattr(google_user, key))
        # copy the record
        updated_goggle_user = existing_google_user.__dict__.copy()
        # commit the record to the database
        google_user_table.update(existing_google_user)
        return updated_goggle_user
    else:
        # create dynmamic class instance
        _google_user = google_user_table.DynamicClass(
            id=uuid.uuid4().hex, userId=user_id,
            authObject=google_user.authObject,
            createdAt=datetime.utcnow(),
            updatedAt=datetime.utcnow())
        # copy the record
        new_google_user = _google_user.__dict__.copy()
        # commit the record to the database
        google_user_table.add(_google_user)
        return new_google_user


@ router.put('/user/{user_id}/auth/google/{auth_id}')
async def update_user_record(user_id: str, auth_id: str, google_user: GoogleUser, authz_id: str = Depends(authz)):

    # begin authz
    user_table = UserTable()
    user = user_table.find(id=user_id)
    # check user for enterpriseId matching authz_id
    if user:
        user = user.pop()
        if user.enterpriseId != authz_id:
            raise http_auth_exception()
    else:
        raise http_not_found_exception(resource=f"user with id {user_id}")
    # end authz

    # find google user based on user_id
    google_user_table = GoogleUserTable()
    existing_google_user = google_user_table.find(id=auth_id)
    if existing_google_user:
        # update record
        existing_google_user = existing_google_user.pop()
        for key in google_user.dict(exclude_unset=True).keys():
            if key != 'id':
                setattr(existing_google_user, key, getattr(google_user, key))
        # copy the record
        updated_goggle_user = existing_google_user.__dict__.copy()
        # commit the record to the database
        google_user_table.update(existing_google_user)
        return updated_goggle_user
    else:
        raise http_not_found_exception(
            resource=f"google user with user id {user_id} and auth id {auth_id}")


@ router.delete('/user/{user_id}/auth/google/{auth_id}')
async def delete(user_id: str, auth_id: str, authz_id: str = Depends(authz)):
    google_user = None

    # begin authz
    user_table = UserTable()
    user = user_table.find(id=user_id)
    # check user for enterpriseId matching authz_id
    if user:
        user = user.pop()
        if user.enterpriseId != authz_id:
            raise http_auth_exception()
    else:
        raise http_not_found_exception(resource=f"user with id {user_id}")
    # end authz

    # find google user based on auth_id
    google_user_table = GoogleUserTable()
    google_user = google_user_table.find(id=auth_id)

    if google_user:
        google_user = google_user.pop()
        # delete record
        google_user_table.delete(google_user)
        return f'auth object {auth_id} deleted for user {user_id}'
    else:
        raise http_not_found_exception(
            resource=f"google user with user id {user_id} and auth id {auth_id}")


###########################################
# Enterprise google auth router below
###########################################


@ router.get('/enterprise/{enterprise_id}/auth/google')
async def read_google_auth(enterprise_id: str,  authz_id: str = Depends(authz)):
    """
    It returns the google auth object for the enterprise

    :param enterprise_id: str = Depends(authz)
    :type enterprise_id: str
    :param authz_id: str = Depends(authz)
    :type authz_id: str
    """

    if enterprise_id != authz_id:
        return http_auth_exception()

    # get the google auth object
    google_auth_table = GoogleAuthTable()
    google_auth = google_auth_table.find(enterpriseId=enterprise_id)
    if google_auth:
        return google_auth.pop().__dict__
    else:
        raise http_not_found_exception(
            resource=f"google auth object for enterprise {enterprise_id}")

    # google_auth = None
    # with engine.connect() as conn:
    #     metadata = db.MetaData()

    #     # look up user id based on slack user id
    #     google_auth_table = db.Table(
    #         'GoogleAuth', metadata, autoload=True, autoload_with=engine)
    #     google_auth = conn.execute(db.select([google_auth_table.c.id, google_auth_table.c.authObject, google_auth_table.c.createdAt, google_auth_table.c.updatedAt, google_auth_table.c.enterpriseId, google_auth_table.c.googleSheetId]).where(
    #         google_auth_table.c.enterpriseId == enterprise_id)).fetchall()
    #     print(f'google auth: {google_auth}')
    #     return google_auth[0] if len(google_auth) > 0 else {}


@ router.post('/enterprise/{enterprise_id}/auth/google')
async def create_google_auth(enterprise_id: str, google_auth: GoogleAuth, authz_id: str = Depends(authz)):
    # TODO: we need to make sure this only creates a single auth file. We don't need more than one per user!

    if enterprise_id != authz_id:
        return http_auth_exception()

    # logging.info(f'google auth: {google_auth}')

    # check if the enterprise already has a google auth object
    google_auth_table = GoogleAuthTable()
    existing_google_auth = google_auth_table.find(enterpriseId=enterprise_id)
    if existing_google_auth:
        # update record
        existing_google_auth = existing_google_auth.pop()
        for key in google_auth.dict(exclude_unset=True).keys():
            if key != 'id':
                setattr(existing_google_auth, key, getattr(google_auth, key))
        # copy the record
        updated_google_auth = existing_google_auth.__dict__.copy()
        # commit the record to the database
        google_auth_table.update(existing_google_auth)
        return updated_google_auth
    else:
        # create record
        _google_auth = google_auth_table.DynamicClass(
            id=uuid.uuid4().hex,
            authObject=google_auth.authObject,
            createdAt=datetime.utcnow(),
            updatedAt=datetime.utcnow(),
            enterpriseId=enterprise_id,
            googleSheetId=google_auth.googleSheetId
        )
        # copy the record
        created_google_auth = _google_auth.__dict__.copy()
        # add the record to the database
        google_auth_table.add(_google_auth)
        return created_google_auth


@ router.put('/enterprise/{enterprise_id}/auth/google/{auth_id}')
async def update_enterprise_record(enterprise_id: str, auth_id: str, google_auth: GoogleAuth, authz_id: str = Depends(authz)):
    if enterprise_id != authz_id:
        return http_auth_exception()

    google_auth_table = GoogleAuthTable()
    existing_google_auth = google_auth_table.find(id=auth_id)
    if existing_google_auth:
        # update record
        existing_google_auth = existing_google_auth.pop()
        for key in google_auth.dict(exclude_unset=True).keys():
            if key != 'id':
                setattr(existing_google_auth, key, getattr(google_auth, key))
        # copy the record
        updated_google_auth = existing_google_auth.__dict__.copy()
        # commit the record to the database
        google_auth_table.update(existing_google_auth)
        return updated_google_auth
    else:
        # raise not found exception
        raise http_not_found_exception(
            resource=f"google auth object for enterprise {enterprise_id} and auth id {auth_id}")


@ router.delete('/enterprise/{enterprise_id}/auth/google/{auth_id}')
async def delete_google_auth(enterprise_id: str, auth_id: str, authz_id: str = Depends(authz)):
    google_user = None
    if enterprise_id != authz_id:
        return http_auth_exception()

    # get the google auth object
    google_auth_table = GoogleAuthTable()
    google_auth = google_auth_table.find(id=auth_id)
    if google_auth:
        google_auth_table.delete(google_auth.pop())
        return f'auth object {auth_id} deleted for enterprise {enterprise_id}'
    else:
        raise http_not_found_exception(
            resource=f"google auth object for enterprise {enterprise_id} and auth id {auth_id}")
