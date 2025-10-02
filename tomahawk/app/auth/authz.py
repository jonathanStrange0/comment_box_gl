import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
import json
import os

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.DEBUG,
                    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def authz(token: str = Depends(oauth2_scheme), team_id: str = None, enterprise_id: str = None):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # logging.info(
    #     f'\n\n\{os.environ.get("TOKEN_SECRET")} \{os.environ.get("ENCRYPTION_ALGORITHM")}\n token: {token}\n\n team id: {team_id}\n\n enterprise id: {enterprise_id}')

    try:
        payload = jwt.decode(token, os.environ.get('TOKEN_SECRET'), algorithms=[
                             os.environ.get('ENCRYPTION_ALGORITHM')])
        logging.info(f'\n\n\ndecrypted jwt: {payload}\n\n\n ')
        return payload['sub'].split('.')[-1]
    except JWTError:
        logging.info(f'\n\n\nJWTError\n\n\n')
        raise credentials_exception
