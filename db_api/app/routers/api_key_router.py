from app.database.models.enterprise import EnterpriseTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception

from fastapi import APIRouter, Request, status, Depends
import requests
import json
import os
import secrets
import logging
from dotenv import load_dotenv
from datetime import datetime
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception


logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

load_dotenv()



router = APIRouter()


def generate_api_key(length):
    return secrets.token_urlsafe(length)

# TODO: add try/catch logic
# TODO: return correct status codes


@router.post('/enterprise/{enterprise_id}/api_key/', status_code=status.HTTP_201_CREATED)
def create(enterprise_id: str, auth_id: str = Depends(authz)):

    # check for required parameters
    if not enterprise_id:
        return http_parameter_exception(parameter='enterprise_id')

    if enterprise_id != auth_id:
        return http_auth_exception()

    key = generate_api_key(64)

    # get enterprise table
    ent = EnterpriseTable()

    # retrieve enterprise
    enterprise = ent.find(id=enterprise_id)

    # check if enterprise exists
    if len(enterprise) == 0:
        raise http_not_found_exception(resource=f'Enterprise {enterprise_id}')

    enterprise = enterprise.pop()

    # update enterprise
    enterprise.apiKey = key

    # copy enterprise to new dict
    enterprise_copy = enterprise.__dict__.copy()

    # update enterprise
    ent.update(enterprise)

    # return enterprise
    return enterprise_copy


@router.delete('/enterprise/{enterprise_id}/api_key')
def delete_record(enterprise_id: str, auth_id: str = Depends(authz)):
    # check for required parameters
    if not enterprise_id:
        return http_parameter_exception(parameter='enterprise_id')

    if enterprise_id != auth_id:
        return http_auth_exception()

    # get enterprise table
    ent = EnterpriseTable()

    # retrieve enterprise
    enterprise = ent.find(id=enterprise_id)

    # check if enterprise exists
    if len(enterprise) == 0:
        raise http_not_found_exception(resource=f'Enterprise {enterprise_id}')

    enterprise = enterprise.pop()

    # update enterprise
    enterprise.apiKey = None

    # copy enterprise to new dict
    enterprise_copy = enterprise.__dict__.copy()

    # update enterprise
    ent.update(enterprise)

    # return enterprise
    return enterprise_copy
