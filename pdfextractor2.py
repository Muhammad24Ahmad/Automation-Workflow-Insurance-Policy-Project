import os
import csv
import re


def extract_policy_tables(pdf_path, output_dir="extracted_policies"):
    """
    Extract tables from PDF and save as CSVs using pdfplumber.
    """
    if not os.path.exists(pdf_path):
        print(f"⚠️ PDF not found: {pdf_path}")
        return []

    try:
        import pdfplumber
    except Exception as e:
        raise RuntimeError(
            "Please install pdfplumber: pip install pdfplumber"
        ) from e

    os.makedirs(output_dir, exist_ok=True)
    saved_files = []

    def clean_and_save(rows, index):
        normalized = []
        for row in rows:
            cleaned_row = [(cell or "").strip() for cell in (row or [])]
            if any(cleaned_row):
                normalized.append(cleaned_row)

        if not normalized:
            return

        file_name = os.path.join(output_dir, f"policy_table_{index}.csv")
        with open(file_name, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerows(normalized)
        print(f"✅ Saved: {file_name}")
        saved_files.append(file_name)

    idx = 1
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for rows in (tables or []):
                if rows:
                    clean_and_save(rows, idx)
                    idx += 1

    return saved_files


def parse_policy_from_csvs(csv_files):
    """
    Scan extracted CSV tables to find Policy Number + Amount.
    """
    policy_pattern = re.compile(r"Policy\s*Number[:\s]*([A-Za-z0-9\-]+)", re.IGNORECASE)
    amount_pattern = re.compile(r"Amount[:\s]*\$?([\d,]+\.?\d*)", re.IGNORECASE)

    result = {"policy_number": None, "amount": None}

    for file in csv_files:
        with open(file, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            for row in reader:
                line = " ".join(row)
                if not result["policy_number"]:
                    m = policy_pattern.search(line)
                    if m:
                        result["policy_number"] = m.group(1)
                if not result["amount"]:
                    m = amount_pattern.search(line)
                    if m:
                        result["amount"] = m.group(1)

                if result["policy_number"] and result["amount"]:
                    return result

    return result
