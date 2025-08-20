from __future__ import print_function
import os
import json
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying scopes, the token may need to be regenerated.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Always resolve paths relative to this file to avoid reading the wrong files.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, "token.json")

# Folder for saving PDF attachments
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Allow configuration via environment variables for portability
CREDS_PATH = os.environ.get("GMAIL_CREDENTIALS_PATH") or os.path.join(BASE_DIR, "credentials.json")
ENV_CREDS_JSON = os.environ.get("GMAIL_CREDENTIALS_JSON")


def save_pdf_attachment(service, msg, msg_id):
    """
    Download PDF attachments from a Gmail message and save them locally.
    """
    saved_files = []
    payload = msg.get("payload", {})

    parts = []
    if "parts" in payload:
        parts.extend(payload["parts"])

    while parts:
        part = parts.pop(0)

        # Nested parts
        if "parts" in part:
            parts.extend(part["parts"])

        filename = part.get("filename")
        mime = part.get("mimeType", "")

        if filename and (filename.lower().endswith(".pdf") or mime == "application/pdf"):
            attach_id = part["body"].get("attachmentId")
            if attach_id:
                attachment = service.users().messages().attachments().get(
                    userId="me", messageId=msg_id, id=attach_id
                ).execute()

                file_data = base64.urlsafe_b64decode(attachment["data"].encode("UTF-8"))

                file_path = os.path.join(DOWNLOAD_DIR, filename)
                with open(file_path, "wb") as f:
                    f.write(file_data)

                saved_files.append(file_path)
                print(f"📥 Downloaded PDF: {file_path}")

    return saved_files


def load_credentials():
    """Load valid credentials, repairing or recreating token.json when needed."""
    creds = None

    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except (ValueError, json.JSONDecodeError):
            try:
                os.remove(TOKEN_PATH)
            except OSError:
                pass
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None

        if not creds:
            flow = None
            if os.path.exists(CREDS_PATH):
                flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
            elif ENV_CREDS_JSON:
                try:
                    client_config = json.loads(ENV_CREDS_JSON)
                except json.JSONDecodeError:
                    raise RuntimeError("Invalid JSON in GMAIL_CREDENTIALS_JSON")
                flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
            else:
                raise FileNotFoundError(
                    f"Provide credentials.json at {CREDS_PATH} or set env vars"
                )

            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return creds


def main():
    creds = load_credentials()
    service = build("gmail", "v1", credentials=creds)

    results = service.users().messages().list(userId="me", maxResults=5).execute()
    messages = results.get("messages", [])

    if not messages:
        print("No emails found.")
        return

    for msg in messages:
        msg_id = msg["id"]
        msg_data = service.users().messages().get(userId="me", id=msg_id).execute()

        saved_files = save_pdf_attachment(service, msg_data, msg_id)

        if saved_files:
            print(f"✅ Email {msg_id} has {len(saved_files)} PDF(s) downloaded")
        else:
            print(f"❌ Email {msg_id} has no PDF attachments")


if __name__ == "__main__":
    main()
