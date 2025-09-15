import os
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
import asyncio

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

async def export_poll_to_sheet(poll_id: int, stats: dict):
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, _sync_export, poll_id, stats)

def _sync_export(poll_id: int, stats: dict):
    service_account_file = os.getenv('GOOGLE_SERVICE_ACCOUNT_FILE')
    spreadsheet_id = os.getenv('GOOGLE_SHEET_ID')

    creds = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)

    values = [
        ["📊 ОПРОС", f"ID: {poll_id}"],
        ["Вопрос", stats["question"]],
        ["Создан", str(stats["created_at"])],
        ["Статус", "Активен" if stats["is_active"] else "Закрыт"],
        [],
        ["Вариант", "👍 Лайков", "👎 Дизлайков"]
    ]

    for opt in stats["options"]:
        values.append([opt["text"], opt["likes"], opt["dislikes"]])

    body = {'values': values}
    range_name = f"Poll_{poll_id}!A1"

    service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption="RAW",
        body=body
    ).execute()