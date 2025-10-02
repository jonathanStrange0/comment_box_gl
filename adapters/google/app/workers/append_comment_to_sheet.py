# add data to a sheet
from googleapiclient.errors import HttpError
from googleapiclient.discovery import build
from adapters.google.get_google_credentials import get_google_credentials
import logging, os

logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")



def append_comment_to_sheet(spreadsheetId: str, range: str, comments: list):
    creds = get_google_credentials()
    try:
        print('trying to add the following to sheet: ', comments )
        body = {
            'values': [comments]
        }
        service = build('sheets', 'v4', credentials=creds)
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheetId, range=range,
            valueInputOption='USER_ENTERED', body=body).execute()
        logging.info('{0} cells appended.'.format(result
                                           .get('updates')
                                           .get('updatedCells')))
        logging.info("result", result)
        link = 'https://docs.google.com/spreadsheets/d/{0}/edit#gid=0&range={1}'.format(
            spreadsheetId, str(result.get('updates').get("updatedRange")).split('!')[1])
    except HttpError as err:
        logging.error(err)
    return link
