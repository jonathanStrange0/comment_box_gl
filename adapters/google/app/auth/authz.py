import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
import json
import os
import requests

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def authz(token: str = Depends(oauth2_scheme), team_id: str = None, enterprise_id: str = None):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # logging.info(
    #     f'\n\n\ntoken: {token}\n\n team id: {team_id}\n\n enterprise id: {enterprise_id}')

    try:
        payload = jwt.decode(token, os.environ.get('TOKEN_SECRET'), algorithms=[
                             os.environ.get('ENCRYPTION_ALGORITHM')])
        # logging.info(f'\n\n\ndecrypted jwt: {payload}\n\n\n ')
        return payload['sub'].split('.')[-1]
    except JWTError:
        raise credentials_exception


# def get_api_key(
#     api_key_header: str = Security(api_key_header),
# ):
#     """Retrieve & validate an API key from the HTTP header"""

#     # If the API Key is present in the header of the request & is valid, return it
#     if api_key_header in API_KEYS:
#         return api_key_header

#     # Otherwise, we can raise a 401
#     raise HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Invalid or missing API Key",
#     )
