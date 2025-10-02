# """create a spreadsheet if one doesn't already exist
# where the output of comment box will be delivered when a user fills in the form.
# """

from get_google_credentials import get_google_credentials

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


def create_spreadsheet(sheet_name='comment_box_output'):
    creds = get_google_credentials()
    spreadsheet = {'properties': {'title': sheet_name}}
    try:
        service = build('sheets', 'v4', credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets().create(
            body=spreadsheet, fields='spreadsheetId').execute()
        if sheet.get('spreadsheetId'):
            id = sheet.get('spreadsheetId')
            range = 'sheet1!A1:B1'
            header_values = [['title', 'message']]
            header = {'values': header_values}
            # add header row
            service.spreadsheets().values().update(spreadsheetId=id, range=range,
                                                   valueInputOption='USER_ENTERED', body=header).execute()
        values = service.spreadsheets().values().get(
            spreadsheetId=sheet.get('spreadsheetId'), range='sheet1').execute()

        if not values:
            print('No data found.')
            return
        print('values:')
        print(values)
    except HttpError as err:
        print(err)
