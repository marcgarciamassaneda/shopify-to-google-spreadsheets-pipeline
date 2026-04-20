import gspread
from oauth2client.service_account import ServiceAccountCredentials

def write_to_googlesheets(dict_to_write, file_name, sheet_number, sheet_title):
    scope = ["https://spreadsheets.google.com/feeds","https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("creds.json",scope)
    client = gspread.authorize(creds)

    sheet = client.open(file_name).get_worksheet(sheet_number)
    sheet.clear()

    # 1. Build headers dynamically
    headers = list(dict.fromkeys(key for item in dict_to_write for key in item.keys()))

    # 2. Build rows
    rows = [headers]

    for item in dict_to_write:
        rows.append([item.get(h, "") for h in headers])
    
    # 3. Update the sheet with all rows at once
    sheet.update("A1", rows)
    sheet.update_title(sheet_title)

    print(f"Data written to {file_name} - {sheet_title}")
