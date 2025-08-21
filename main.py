from pdfextractor2 import extract_policy_tables, parse_policy_from_csvs
from emailattachment import (
    fetch_latest_email,
    save_pdf_attachment,
    extract_email_body,
    parse_policy_from_text,
)
from supabase_config import query_policy_from_db


def main():
    service, msg_data = fetch_latest_email()
    if not msg_data:
        return

    msg_id = msg_data["id"]

    # 1️⃣ Try to download PDF attachments
    saved_files = save_pdf_attachment(service, msg_data, msg_id)

    policy_info = None

    if saved_files:
        print(f"✅ Found {len(saved_files)} PDF(s), extracting tables...")
        for pdf_file in saved_files:
            try:
                saved_csvs = extract_policy_tables(pdf_file)
                print(f"📊 Extracted {len(saved_csvs)} CSV table(s) from {pdf_file}")

                # Parse Policy Number + Amount from CSVs
                policy_info = parse_policy_from_csvs(saved_csvs)
                if policy_info["policy_number"]:
                    break  # stop if we found policy number
            except Exception as e:
                print(f"❌ Failed to extract tables from {pdf_file}: {e}")

    # 2️⃣ If no policy info from PDF, fall back to email body
    if not policy_info or not policy_info["policy_number"]:
        print("➡️ Falling back to email body parsing...")
        body = extract_email_body(msg_data)
        policy_info = parse_policy_from_text(body)

    print("📩 Extracted Policy Info:", policy_info)

    # 3️⃣ Query Supabase DB with Policy Number
    if policy_info and policy_info.get("policy_number"):
        query_data = query_policy_from_db(policy_info["policy_number"])

        if int(policy_info.get("amount")) <= query_data[0]['amount_remaining']:
            print('Proved')
        else:
            print('Not Proved')
    else:
        print("⚠️ No Policy Number found in PDF or Email body.")


if __name__ == "__main__":
    main()
