import os
import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive"]

creds: Credentials = None

if os.path.exists(path="token.json"):
	creds = Credentials.from_authorized_user_file(filename="token.json", scopes=SCOPES)
if not creds or not creds.valid:
	if creds and creds.expired and creds.refresh_token:
		creds.refresh(Request())
	else:
		flow: InstalledAppFlow = InstalledAppFlow.from_client_secrets_file(
			client_secrets_file="gdrive/credentials.json", scopes=SCOPES
		)
		creds = flow.run_local_server(port=0)
	
	with open(file="token.json", mode="w") as token:
		token.write(creds.to_json())

try:
	service = build(serviceName="drive", version="v3", credentials=creds)
	
	response: dict = service.files().list(
		q="name='TutorialBackup2022' and mimeType='application/vnd.google-apps.folder'",
		spaces="drive"
	).execute()
	
	if not response["files"]:
		file_metadata: dict = {
			"name": "TutorialBackup2022",
			"mimeType": "application/vnd.google-apps.folder",
		}
		
		file: dict = service.files().create(body=file_metadata, fields="id").execute()
		folder_id = file.get("id")
		
	else:
		folder_id = response["files"][0]["id"]
		
	for file in os.listdir(path="gdrive/backupfiles"):
		file_metadata: dict = {
			"name": file,
			"parents": [folder_id]
		}
		
		media = MediaFileUpload(filename=f"gdrive/backupfiles/{file}")
		upload_file = service.files().create(body=file_metadata, media_body=media, fields="id").execute()
		print(f"Backup file: {file}")

except HttpError as error:
	print(f"Error: {str(error)}")
