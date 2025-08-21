from __future__ import print_function
import os
import json
import base64
import re
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, "token.json")

DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

CREDS_PATH = os.environ.get("GMAIL_CREDENTIALS_PATH") or os.path.join(BASE_DIR, "credentials.json")
ENV_CREDS_JSON = os.environ.get("GMAIL_CREDENTIALS_JSON")


def save_pdf_attachment(service, msg, msg_id):
    saved_files = []
    payload = msg.get("payload", {})
    parts = []
    if "parts" in payload:
        parts.extend(payload["parts"])

    while parts:
        part = parts.pop(0)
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


def extract_email_body(msg):
    """Extracts plain text body from email."""
    payload = msg.get("payload", {})
    body = ""

    def get_body(part):
        data = part.get("body", {}).get("data")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        return ""

    if "parts" in payload:
        for part in payload["parts"]:
            mime = part.get("mimeType", "")
            if mime == "text/plain":
                body += get_body(part)
    else:
        body += get_body(payload)

    return body.strip()


def parse_policy_from_text(text):
    """
    Find Policy Number and Amount from email body.
    Example patterns:
    Policy Number: HI-1980-305768
    Amount: 1250.50
    """
    policy_pattern = r"(?i)(?:policy[_\s]*number|policy[_\s]*id|insurance[_\s]*number|insurance[_\s]*id)[:\s]*([A-Za-z0-9\-]+)"
    amount_pattern = r"(?:amount[_\s]*requested|requested[_\s]*amount|amount)[:\s]*\$?([\d,]+\.?\d*)"


    policy = re.search(policy_pattern, text, re.IGNORECASE)
    amount = re.search(amount_pattern, text, re.IGNORECASE)

    return {
        "policy_number": policy.group(1) if policy else None,
        "amount": amount.group(1) if amount else None,
    }


def load_credentials():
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
                raise FileNotFoundError(f"Provide credentials.json at {CREDS_PATH} or set env vars")

            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return creds

def fetch_latest_email():
    creds = load_credentials()
    service = build("gmail", "v1", credentials=creds)

    results = service.users().messages().list(userId="me", maxResults=1).execute()
    messages = results.get("messages", [])

    if not messages:
        print("No emails found.")
        return None, None

    msg_id = messages[0]["id"]
    msg_data = service.users().messages().get(userId="me", id=msg_id).execute()

    return service, msg_data
