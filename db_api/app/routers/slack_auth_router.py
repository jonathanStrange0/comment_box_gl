from app.database.models.enterprise import EnterpriseTable
from app.database.models.slack_auth import SlackAuthTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception, http_already_exists_exception, http_error_exception

from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from app.schemas.db_schema import SlackAuth
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception

import json
import uuid
from datetime import datetime
import os
import requests
from dotenv import load_dotenv

import logging
# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
# logging.basicConfig(filename = current_filename + '.log', level=logging.DEBUG)
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

load_dotenv()


# Define the name of HTTP header to retrieve an API key from

router = APIRouter()

# TODO: add try/catch logic
# TODO: return correct status codes


@router.get('/slack_auth')
async def read(enterprise_id: str = None, team_id: str = None, auth_id: str = Depends(authz)):
    """
    > This function takes in an enterprise id or a team id and returns the corresponding slack auth
    information

    :param enterprise_id: str = None, team_id: str = None, auth_id: str = Depends(authz)
    :type enterprise_id: str
    :param team_id: str = None,
    :type team_id: str
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: A dictionary of the results of the query.
    """

    # check for parameters
    if not enterprise_id and not team_id:
        raise http_parameter_exception(parameter="enterprise_id or team_id")
    if not auth_id:
        raise http_auth_exception()

    # get slack auth info from db
    slack_auth_table = SlackAuthTable()
    slack_auth = None
    if enterprise_id:
        # begin authz
        # check authz matches enterprise id
        if enterprise_id != auth_id:
            raise http_auth_exception()
        # end authz
        slack_auth = slack_auth_table.find(enterpriseId=enterprise_id)
    elif team_id:
        # begin authz
        # get enterprise id from db
        enterprise_table = EnterpriseTable()
        enterprise = enterprise_table.find(SlackTeamId=team_id)
        if not enterprise:
            raise http_not_found_exception(
                resource=f"enterprise for team_id: {team_id}")
        enterprise_id = enterprise.pop().id
        # check authz matches enterprise id
        if enterprise_id != auth_id:
            raise http_auth_exception()
        # end authz
        slack_auth = slack_auth_table.find(teamId=team_id)
    else:
        raise http_parameter_exception(parameter="enterprise_id or team_id")

    if not slack_auth:
        raise http_not_found_exception(
            resource=f"slack auth for {enterprise_id} or {team_id}")

    return slack_auth.pop().__dict__


@router.get('/slack_auth/{id}')
async def read(id: str, auth_id: str = Depends(authz)):
    """
        Read from database
    """

    # check for parameters
    if not id:
        raise http_parameter_exception(parameter="id")
    if not auth_id:
        raise http_auth_exception()

    # get slack auth info from db
    slack_auth_table = SlackAuthTable()
    slack_auth = slack_auth_table.find(id=id)

    if not slack_auth:
        raise http_not_found_exception(
            resource=f"slack auth for id: {id}")

    # begin authz
    # check authz matches enterprise id
    if slack_auth[0].enterpriseId != auth_id:
        raise http_auth_exception()
    # end authz

    return slack_auth[0].__dict__


@router.post('/slack_auth')
async def create(slack_auth: SlackAuth, auth_id: str = Depends(authz)):
    # TODO: we need to make sure this only creates a single auth file. We don't need more than one per user!

    # check for parameters
    if not slack_auth:
        raise http_parameter_exception(parameter="slack_auth")
    if not auth_id:
        raise http_auth_exception()

    # begin authz
    # check authz matches enterprise id
    if slack_auth.enterpriseId != auth_id:
        raise http_auth_exception()
    # end authz

    # check for existing slack auth
    slack_auth_table = SlackAuthTable()
    slack_auth_results = slack_auth_table.find(
        enterpriseId=slack_auth.enterpriseId)
    if slack_auth_results:
        raise http_already_exists_exception(
            resource=f"slack auth for enterpriseId: {slack_auth.enterpriseId}")
    else:
        # create slack auth
        new_slack_auth = slack_auth_table.DynamicClass(id=uuid.uuid4().hex,
                                                       enterpriseId=slack_auth.enterpriseId,
                                                       authObject=slack_auth.authObject,
                                                       teamId=slack_auth.teamId,
                                                       teamName=slack_auth.teamName,
                                                       botId=slack_auth.botId,
                                                       botUserId=slack_auth.botUserId,
                                                       accessToken=slack_auth.accessToken,
                                                       slackUserId=slack_auth.slackUserId,
                                                       outputChannel=slack_auth.outputChannel,
                                                       createdAt=datetime.utcnow(),
                                                       updatedAt=datetime.utcnow(),
                                                       )
        # make copy of slack auth
        new_slack_auth_copy = new_slack_auth.__dict__.copy()

        # add to db
        try:
            slack_auth_table.add(new_slack_auth)
        except Exception as e:
            raise http_error_exception(error=e)
        # return slack auth
        return new_slack_auth_copy


@router.put('/slack_auth/{id}')
async def update_record(id: str, slack_auth: SlackAuth, auth_id: str = Depends(authz)):
    # logging.info(f'slack auth: {slack_auth}')

    # check for parameters
    if not slack_auth or not len(id) == 32:
        raise http_parameter_exception(parameter="slack_auth or slack_auth.id")
    if not auth_id:
        raise http_auth_exception()

    # check for existing slack auth
    slack_auth_table = SlackAuthTable()
    existing_slack_auth = slack_auth_table.find(id=id)
    if existing_slack_auth:
        # update slack auth
        existing_slack_auth = existing_slack_auth[0]
        # begin authz
        # check authz matches enterprise id
        if existing_slack_auth.enterpriseId != auth_id:
            raise http_auth_exception()
        # end authz
        for key in slack_auth.dict(exclude_unset=True):
            if key != 'id':
                setattr(existing_slack_auth, key, getattr(slack_auth, key))
        # make copy of slack auth
        existing_slack_auth_copy = existing_slack_auth.__dict__.copy()
        # update db
        try:
            slack_auth_table.update(existing_slack_auth)
        except Exception as e:
            raise http_error_exception(error=e)
        # return slack auth
        return existing_slack_auth_copy
    else:
        raise http_not_found_exception(
            resource=f"slack auth for enterpriseId: {slack_auth.enterpriseId}")


@router.delete('/slack_auth/{id}')
async def delete_record(id: str, auth_id: str = Depends(authz)):

    # check for parameters
    if not len(id) == 32:
        raise http_parameter_exception(parameter="id")
    if not auth_id:
        raise http_auth_exception()

    # begin authz
    # check authz matches enterprise id
    slack_auth_table = SlackAuthTable()
    slack_auth = slack_auth_table.find(id=id)
    if slack_auth:
        if slack_auth[0].enterpriseId != auth_id:
            raise http_auth_exception()
        else:
            try:
                slack_auth_table.delete(slack_auth[0])
            except Exception as e:
                raise http_error_exception(error=e)
            return {"success": True, "message": f"SlackAuth object {id} deleted successfully"}
    else:
        raise http_not_found_exception(
            resource=f"slack auth for id: {id}")

    # with engine.connect() as conn:
    #     metadata = db.MetaData()

    #     # look up user id based on slack user id
    #     table = db.Table(
    #         'SlackAuth', metadata, autoload=True, autoload_with=engine)
    #     # Check for authz
    #     try:
    #         auth_id_column = conn.execute(db.select(
    #             [table.c.id, table.c.enterpriseId]).where(table.c.enterpriseId == auth_id))
    #         auth_id_column = dict(auth_id_column.first())
    #         if table['id'] != id:
    #             return http_auth_exception()
    #     except Error as e:
    #         logging.error(e)
    #         return http_auth_exception()

    #     stmt = table.delete().where(table.c.id == id)
    #     engine.execute(stmt)

    # return f'Slack Auth object {id} deleted successfully.'
