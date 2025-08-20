from pdfextractor2 import extract_policy_tables
from emailattachment import main
import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


from pdfextractor2 import extract_policy_tables
from emailattachment import main as check_gmail_attachments

if __name__ == "__main__":
    # Use a raw string on Windows to avoid escape-sequence issues.
    # pdf_file = r"D:\AAASK\Automation Workflow\pdfs\insurance_tables.pdf"
    # tables = extract_policy_tables(pdf_file)
    # print(f"\nTotal policy tables extracted: {len(tables)}")

    # Check recent emails for PDF attachments
    check_gmail_attachments()
