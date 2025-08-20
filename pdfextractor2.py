import tabula
import os

def extract_policy_tables(pdf_path, output_dir="extracted_policies"):
    """
    Extracts key-value style policy tables from PDF using Tabula.
    Saves each policy table as a separate CSV file.
    """
    # Extract all tables
    tables = tabula.read_pdf(pdf_path, pages="all", multiple_tables=True, lattice=True)

    if not tables:
        print("⚠️ No tables found. Try lattice=False (stream mode).")
        return []

    os.makedirs(output_dir, exist_ok=True)

    for i, df in enumerate(tables, start=1):
        # Clean empty rows/cols
        df = df.dropna(how="all", axis=0).dropna(how="all", axis=1)

        # Save each table as CSV
        file_name = os.path.join(output_dir, f"policy_table_{i}.csv")
        df.to_csv(file_name, index=False, header=False, encoding="utf-8-sig")
        print(f"✅ Saved: {file_name}")

    return tables


# Example usage
