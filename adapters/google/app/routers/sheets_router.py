from fastapi import APIRouter, Request, status, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
import requests
import json
import os
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from app.schemas.comment_schema import Comment
from app.auth.get_auth_token import get_auth_token
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception
from httplib2 import Http
import aiohttp

import logging

# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
logging.basicConfig(level=logging.DEBUG,
                    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


router = APIRouter()


def timestamp():
    return str(datetime.utcnow().isoformat(sep=" "))


def credentials_to_dict(credentials):
    return {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    }


async def save_new_credentials(
    new_credentials: dict,
    old_credentials: dict,
    user_id: str,
    auth_token: str,
    session: aiohttp.ClientSession,
):
    token = ""
    auth_header = auth_header = {"Authorization": auth_token}

    new_creds = credentials_to_dict(new_credentials)
    # logging.info(f'new credentials: {new_creds}')
    # logging.info(f'old credentials: {old_credentials}')
    if new_creds != old_credentials:
        ent = None
        # TODO make this aiohttp request
        async with session.get(
            f"http://db/enterprise", params={"user_id": user_id}, headers=auth_header
        ) as resp:
            ent = await resp.json() if resp.status == 200 else None

        # store in the database

        # logging.info(f'saving new credentials for user {user_id}')
        body = {"auth_object": new_creds, "user_id": user_id}
        try:
            # TODO make this aiohttp request
            async with session.post(
                f"http://db/user/{user_id}/auth/google", json=body, headers=auth_header
            ) as resp:
                user_res = await resp.json() if resp.status == 200 else None
            # user_res = requests.post(
            #     f'http://db/user/{user_id}/auth/google', json=body, headers=auth_header)
        except Exception as e:
            logging.error(
                f"there was an error saving the user's credentials: {error}")
        try:
            # TODO make this aiohttp request
            async with session.post(
                f'http://db/enterprise/{ent["id"]}/auth/google',
                json={"auth_object": new_creds, "enterprise_id": ent["id"]},
                headers=auth_header,
            ) as resp:
                ent_res = await resp.json() if resp.status == 200 else None

        except Exception as e:
            logging.error(
                f"there was an error saving the enterprise's credentials: {error}"
            )


async def update_sheet_id(
    sheet_id: str,
    enterprise_id: str,
    user_id: str,
    google_auth_id: str,
    auth_token: str,
    session: aiohttp.ClientSession,
):
    try:
        header = {"Authorization": auth_token}
        # TODO make this aiohttp request
        async with session.put(
            f"http://db/enterprise/{enterprise_id}/auth/google/{google_auth_id}",
            json={"googleSheetId": sheet_id},
            headers=header,
        ) as resp:
            ent_req = await resp.json() if resp.status == 200 else None

    except Exception as e:
        logging.error("There was an error updating the sheet id\n", e)


@router.post(
    "/output_sheet/{user_id}", tags=["Sheets"], status_code=status.HTTP_201_CREATED
)
async def create_output_sheet(
    user_id: str, request: Request, auth_id: str = Depends(authz)
):
    """get or create a google spreadsheet that can be used to track requests.

    Returns:
        Dict: {user_id: str, sheet_id: srt}
    """

    # TODO: add sheet name as query parameter
    if auth_id:
        async with aiohttp.ClientSession() as session:

            auth_obj = {}
            user = {}
            auth_header = {"Authorization": request.headers["Authorization"]}
            try:
                # TODO make this aiohttp request
                async with session.get(
                    f"http://db/enterprise/{auth_id}/auth/google", headers=auth_header
                ) as res:
                    auth_obj = await res.json() if res.status == 200 else {}

            except Exception as e:
                logging.error(e)
                return res.json()

            if auth_obj:
                if "googleSheetId" in auth_obj.keys() and auth_obj["googleSheetId"]:
                    # If there is a sheet id after finding the user, return it
                    return {"user_id": user_id, "sheet_id": auth_obj["googleSheetId"]}
                else:
                    try:
                        # logging.info(type(auth_obj))
                        logging.info(f"auth object: {auth_obj}")
                        spreadsheet = {"properties": {
                            "title": "comment_box_output"}}
                        creds = Credentials(
                            "access_token",
                            refresh_token=auth_obj["authObject"]["refresh_token"],
                            token_uri=auth_obj["authObject"]["token_uri"],
                            client_id=auth_obj["authObject"]["client_id"],
                            client_secret=auth_obj["authObject"]["client_secret"],
                        )

                        service = build(
                            "sheets", "v4", credentials=creds, cache_discovery=False
                        )

                        # Call the Sheets API
                        sheet = (
                            service.spreadsheets()
                            .create(body=spreadsheet, fields="spreadsheetId")
                            .execute()
                        )
                        if sheet.get("spreadsheetId"):
                            id = sheet.get("spreadsheetId")
                            range = "sheet1!A1:F1"
                            header_values = [
                                [
                                    "title",
                                    "message",
                                    "customers",
                                    "value",
                                    "reporter",
                                    "date",
                                ]
                            ]
                            header = {"values": header_values}
                            # add header row
                            service.spreadsheets().values().update(
                                spreadsheetId=id,
                                range=range,
                                valueInputOption="USER_ENTERED",
                                body=header,
                            ).execute()
                        values = (
                            service.spreadsheets()
                            .values()
                            .get(
                                spreadsheetId=sheet.get("spreadsheetId"), range="sheet1"
                            )
                            .execute()
                        )

                        if not values:
                            return "Could not create spreadsheet"

                        # logging.info('values:')
                        # logging.info(values)
                        # It's possible that the credentials created above are new via a refresh token
                        # we must save them so they're useful next time.
                        # TODO: Pass to worker queue6
                        await save_new_credentials(
                            new_credentials=creds,
                            old_credentials=auth_obj["authObject"],
                            user_id=user_id,
                            auth_token=request.headers["Authorization"],
                            session=session,
                        )

                        await update_sheet_id(
                            sheet_id=sheet.get("spreadsheetId"),
                            enterprise_id=auth_id,
                            user_id=None,
                            google_auth_id=auth_obj["id"],
                            auth_token=request.headers["Authorization"],
                            session=session,
                        )

                        return {
                            "user_id": user_id,
                            "sheet_id": sheet.get("spreadsheetId"),
                        }
                        # update
                    except HttpError as err:
                        return err

            else:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Google Authorization has not been completed for this user or Enterprise",
                    headers={
                        "Authorization": f'{request.headers["Authorization"]}'},
                )

    else:
        raise http_auth_exception()


@router.post(
    "/user/{id}/sheet/comment", status_code=status.HTTP_201_CREATED, tags=["Sheets"]
)
async def add_comment(
    id: str, comment: Comment, request: Request, auth_id: str = Depends(authz)
):
    """
    It takes a comment object, and adds it to a google sheet

    :param id: the user id
    :type id: str
    :param comment: Comment = Body(..., embed=True)
    :type comment: Comment
    :param request: Request - this is the request object that is passed to the function
    :type request: Request
    :param auth_id: str = Depends(authz)
    :type auth_id: str
    :return: The link to the google sheet
    """
    logging.info(f"request: {request}")

    if not auth_id:
        return http_auth_exception()
    if not id or not comment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing user id or comment object",
        )

    auth_header = {"Authorization": request.headers["Authorization"]}
    try:
        cust_str = ""
        # value = 0
        if len(comment.customers) > 1:
            cust_str = ", ".join(comment.customers)
        else:
            cust_str = comment.customers[0] if comment.customers else ""

        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"http://db/user/{id}/auth/google", headers=auth_header
            ) as res:
                logging.info(f"response: {res.status}")
                if res.status == 404:
                    raise HTTPException(
                        status_code=status.HTTP_424_FAILED_DEPENDENCY,
                        detail="User has not authenticated with google yet.",
                        headers={"Authorization": "Bearer"},
                    )
                auth_obj = await res.json()

                sheet_id = (
                    auth_obj["googleSheetId"] if auth_obj["googleSheetId"] else None
                )
                if not sheet_id:
                    # create a new sheet
                    # TODO make this aiohttp request
                    async with session.post(
                        f"http://google/output_sheet/{id}", headers=auth_header
                    ) as res:
                        sheet_id = await res.json() if res.status == 201 else None

                creds = Credentials.from_authorized_user_info(
                    auth_obj["authObject"])
                # testing refresh tokens
                # creds.expiry = datetime.now() - timedelta(seconds=3600)
                # end testing refresh tokens
                logging.info(f"creds? {creds.__dict__}")

                if creds.expired and creds.refresh_token:
                    logging.info("refreshing creds")
                    try:
                        creds.refresh(GoogleRequest())
                    except Exception as e:
                        # Handle the error appropriately
                        print("Failed to refresh credentials: {}".format(e))

                body = {
                    "values": [
                        [
                            comment.title,
                            comment.message,
                            cust_str,
                            comment.value,
                            comment.reporter,
                            timestamp(),
                        ]
                    ]
                }
                service = build(
                    "sheets", "v4", credentials=creds, cache_discovery=False
                )
                result = (
                    service.spreadsheets()
                    .values()
                    .append(
                        spreadsheetId=sheet_id,
                        range="sheet1",
                        valueInputOption="USER_ENTERED",
                        body=body,
                    )
                    .execute()
                )
                logging.info(
                    "{0} cells appended.".format(
                        result.get("updates").get("updatedCells")
                    )
                )
                logging.info("result", result)
                link = "https://docs.google.com/spreadsheets/d/{0}/edit#gid=0&range={1}".format(
                    sheet_id,
                    str(result.get("updates").get(
                        "updatedRange")).split("!")[1],
                )

                # TODO: Pass to worker queue
                await save_new_credentials(
                    new_credentials=creds,
                    old_credentials=auth_obj["authObject"],
                    user_id=id,
                    auth_token=request.headers["Authorization"],
                    session=session,
                )

                return link
    except HttpError as err:
        logging.error(err)
        return err
