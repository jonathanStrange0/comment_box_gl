from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from app.schemas.user_schema import User
from app.workers.get_google_credentials import get_google_credentials
from app.auth.get_auth_token import get_auth_token

import google.oauth2.credentials
import google_auth_oauthlib.flow

import json
import requests
import aiohttp
import os
import logging

logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

router = APIRouter()


@router.get("/user/{user_id}/auth", tags=["Oauth"])
async def get_auth(user_id):
    """
    call this endpoint to initiate the google oauth flow
    """

    flow = google_auth_oauthlib.flow.Flow.from_client_secrets_file(
        "/google/app/workers/credentials.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )

    # flow.redirect_uri = f'http://127.0.0.1:8181/google/oauth2callback/{user_id}'s
    flow.redirect_uri = f'{os.environ.get("NGROK_HOST")}/google/oauth2callback'

    # logging.info(f'redirect url {flow.redirect_uri}')

    authorization_url, state = flow.authorization_url(
        # Enable offline access so that you can refresh an access token without
        # re-prompting the user for permission. Recommended for web server apps.
        access_type="offline",
        state=user_id,
        # Enable incremental authorization. Recommended as a best practice.
        include_granted_scopes="true",
    )

    # creds = get_google_credentials()
    return RedirectResponse(authorization_url)


@router.get("/oauth2callback/", tags=["Oauth"])
async def get_auth(request: Request, code=None, state=None):
    """
    Redirect endpoint for google oauth. Access code is exchanged for a token here.
    """
    # print('request: ', request)

    # get auth token
    token = get_auth_token(user_id=state)
    auth_header = {"Authorization": f"Bearer {token}"}

    flow = google_auth_oauthlib.flow.Flow.from_client_secrets_file(
        "/google/app/workers/credentials.json",
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
        state=state,
    )
    # flow.redirect_uri = f'http://127.0.0.1:8181/google/oauth2callback/{user_id}'
    flow.redirect_uri = f'{os.environ.get("NGROK_HOST")}/google/oauth2callback'
    # We should likely use some kind of dynamic url creation like the one below, but need to handle the porxy
    # str(request.url.scheme) + '://' + str(request.client.host) + str(request.url.path)
    authorization_response = str(request.url)
    # logging.info(f'auth url: {authorization_response}')
    flow.fetch_token(authorization_response=authorization_response)
    credentials = flow.credentials

    # store in the database
    creds_dict = credentials_to_dict(credentials)
    logging.info(f"\n\ncreds dict: {creds_dict}\n\n")

    # add to enterprise level
    async with aiohttp.ClientSession() as session:
        await save_enterprise_credentials(
            credentials=creds_dict,
            user_id=state,
            googleSheetId="",
            token=token,
            session=session,
        )

        # create google sheet for the user's enterprise if necessary:
        sheet_id = None
        async with session.post(
            f'{os.environ.get("NGROK_HOST")}/google/output_sheet/{state}',
            headers=auth_header,
        ) as sheet_id:
            sheet_id = await sheet_id.json() if sheet_id.status != 409 else None

        body = {
            "authObject": creds_dict,
            "user_id": state,
            "googleSheetId": sheet_id["sheet_id"] if sheet_id is not None else "",
        }
        async with session.post(
            f'{os.environ.get("NGROK_HOST")}/db/user/{state}/auth/google',
            json=body,
            headers=auth_header,
        ) as res:
            res = await res.json()

    return RedirectResponse(os.environ.get("NGROK_HOST"))


def credentials_to_dict(credentials):
    return {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    }


async def save_enterprise_credentials(
    credentials: dict,
    user_id: str,
    googleSheetId: str,
    token: str,
    session: aiohttp.ClientSession,
):
    # get enterprise
    # logging.info(
    # f'\n\n\n\n Have started save ent creds for \n{user_id} \n{credentials} \n{googleSheetId}')
    # TODO make this aiohttp request
    ent = None
    async with session.get(
        f'{os.environ.get("NGROK_HOST")}/db/enterprise?user_id={user_id}',
        headers={"Authorization": f"Bearer {token}"},
    ) as ent:
        # logging.info(f'\n\nent res status: {ent.status_code}\n\n')
        ent = await ent.json() if ent.status != 404 else None

    # post to ent/auth/google to save creds
    body = {"authObject": credentials, "googleSheetId": googleSheetId}
    async with session.post(
        f'{os.environ.get("NGROK_HOST")}/db/enterprise/{ent["id"]}/auth/google',
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    ) as res:
        # logging.info(f'finished with response: \n{res.json()}\n\n\n\n')
        pass

    # logging.info(f'finished with response: \n{res.json()}\n\n\n\n')
