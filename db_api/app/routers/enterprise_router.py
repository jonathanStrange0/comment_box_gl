from app.database.models.enterprise import EnterpriseTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception, http_already_exists_exception


from fastapi.security import OAuth2PasswordBearer
from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import Enterprise
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception

import json
import uuid
from datetime import datetime
import os
from app.database.create_engine import create_engine

import aiohttp
import requests
from dotenv import load_dotenv
import logging
# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

load_dotenv()


router = APIRouter()

# TODO: add try/catch logic


@router.get('/enterprise/{enterprise_id}')
async def read_ent_by_id(enterprise_id: str, auth_id: str = Depends(authz)):
    """
    "This function returns an enterprise by id, if the user is authorized to do so."

    :param `enterprise_id`: The ID of the enterprise to be retrieved
    :type enterprise_id: str
    \n
    :param `auth_id`: The id of the user making the request
    :type auth_id: str
    \n
    :return: An object.
    """

    logging.info(f'enterprise_id:{enterprise_id}')

    # check for parameters
    if not enterprise_id:
        raise http_parameter_exception(parameter="enterprise_id")

    # begin authz
    if enterprise_id != auth_id:
        return http_auth_exception()
    # end authz

    # get enterprise table
    enterprise_table = EnterpriseTable()

    # get enterprise
    enterprise = enterprise_table.find(id=enterprise_id)

    # return enterprise
    return enterprise[0].__dict__ if enterprise else None


@router.get('/enterprise')
async def read_ent_by_user_or_team_id(request: Request, slack_team_id: str = None, user_id: str = None, auth_id: str = Depends(authz)):
    """
    `read` returns the enterprise record for the given slack team id or user id

    :param request: The request object that was sent to the function
    :type request: Request
    :param slack_team_id: The Slack team ID of the enterprise
    :type slack_team_id: str
    :param user_id: The user id of the user you want to look up
    :type user_id: str
    :return: The enterprise object is being returned.
    """

   # check for parameters
    if not slack_team_id and not user_id:
        raise http_parameter_exception(
            parameter="please include either a slack_team_id or user_id")
    if not auth_id:
        return http_auth_exception()

    # get enterprise table
    enterprise_table = EnterpriseTable()
    result = None

    # get enterprise by slack team id
    if slack_team_id:
        logging.info(f'slack team id:{slack_team_id}')
        enterprise = enterprise_table.find(SlackTeamId=slack_team_id)
        if enterprise:
            result = enterprise[0].__dict__
        else:
            raise http_not_found_exception(
                resource=f"enterprise with slack_team_id: {slack_team_id}")

    # get enterprise by user id if slack team id is not provided
    if user_id and not result:
        # logging.info(f'user id:{user_id}')
        async with aiohttp.ClientSession() as session:
            async with session.get(f'http://db/user',
                                   params={'user_id': user_id},
                                   headers={'Authorization': f'{request.headers["Authorization"]}'}) as resp:
                user = await resp.json()
                enterprise = enterprise_table.find(id=user['enterpriseId'])
                if enterprise:
                    result = enterprise[0].__dict__
                else:
                    raise http_not_found_exception(
                        resource=f"enterprise with user_id: {user_id}")

            # user = await s.get(
            #     f'http://db/user', params={'user_id': user_id},
            #     headers={'Authorization': f'{request.headers["Authorization"]}'})
    #     user = user.json()
    #     enterprise = enterprise_table.find(id=user['enterpriseId'])
    #     if enterprise:
    #         result = enterprise[0].__dict__
    #     else:
    #         raise http_not_found_exception(
    #             resource=f"enterprise with user_id: {user_id}")
    # logging.info(f'result:{result}')
    # begin authz
    if result and result['id'] != auth_id:
        raise http_auth_exception()
    # end authz

    return dict(result) if result else {}


@router.post('/enterprise')
async def create(enterprise: Enterprise):
    """
    Create a new enterprise in the database

    :param enterprise: Enterprise - this is the enterprise object that is passed in from the request
    body
    :type enterprise: Enterprise
    :return: The enterprise_copy is being returned.
    """

    # get enterprise table
    enterprise_table = EnterpriseTable()

    # check for existing enterprise
    existing_enterprise = enterprise_table.find(name=enterprise.name)
    if existing_enterprise:
        raise http_already_exists_exception(
            resource=f"enterprise with name: {enterprise.name}")

    # create enterprise
    new_enterprise = enterprise_table.DynamicClass(
        id=uuid.uuid4().hex,
        name=enterprise.name,
        email=enterprise.email,
        logo=enterprise.logo,
        feedbackPrompts=enterprise.feedbackPrompts,
        googleSheetOutputId=enterprise.googleSheetOutputId,
        slackOutputChannel=enterprise.slackOutputChannel,
        SlackTeamId=enterprise.slackTeamId,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow(),
    )

    # make copy of enterprise
    enterprise_copy = new_enterprise.__dict__.copy()

    # save enterprise
    enterprise_table.add(new_enterprise)

    # return enterprise
    return enterprise_copy


@router.put('/enterprise/{enterprise_id}')
async def update_record(enterprise_id: str, enterprise: Enterprise, auth_id: str = Depends(authz)):
    """
    It updates an enterprise record in the database.

    :param enterprise_id: str - the id of the enterprise to update
    :type enterprise_id: str
    :param enterprise: Enterprise - this is the Enterprise model that we created earlier
    :type enterprise: Enterprise
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: The enterprise_copy is being returned.
    """

    # begin authz
    if enterprise_id != auth_id:
        return http_auth_exception()
    # end authz

    # get enterprise table
    enterprise_table = EnterpriseTable()

    # get enterprise
    ent = enterprise_table.find(id=enterprise_id)

    # check for existing enterprise
    if not ent:
        raise http_not_found_exception(
            resource=f"enterprise with id: {enterprise_id}")

    ent = ent.pop()

    # update enterprise
    updated_enterprise_values = enterprise.dict(exclude_unset=True)
    for key in updated_enterprise_values.keys():
        setattr(ent, key, updated_enterprise_values[key])

    # copy enterprise
    enterprise_copy = ent.__dict__.copy()

    # update enterprise
    enterprise_table.update(ent)

    # return enterprise
    return enterprise_copy


@router.delete('/enterprise/{enterprise_id}')
async def delete_record(enterprise_id: str, auth_id: str = Depends(authz)):
    """
    It deletes an enterprise object.

    :param enterprise_id: The id of the enterprise to be deleted
    :type enterprise_id: str
    :param enterprise: Enterprise - this is the model that we're using to create the object
    :type enterprise: Enterprise
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: A string
    """

    # begin authz
    if enterprise_id != auth_id:
        return http_auth_exception()
    # end authz

    # get enterprise table
    enterprise_table = EnterpriseTable()

    # get enterprise
    enterprise = enterprise_table.find(id=enterprise_id)

    # check for existing enterprise
    if not enterprise:
        raise http_not_found_exception(
            resource=f"enterprise with id: {enterprise_id}")

    # delete enterprise
    enterprise_table.delete(enterprise[0])

    # return confirmation
    return f'Enterprise object {enterprise_id} deleted successfully.'
