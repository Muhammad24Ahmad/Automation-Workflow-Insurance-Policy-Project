import tabula
import os

def extract_tables_tabula(pdf_path, output_dir="extracted_tables"):
    """
    Extracts all tables from PDF using Tabula.
    Saves each table as a separate CSV file (no merging).
    """
    # Extract all tables from PDF
    tables = tabula.read_pdf(pdf_path, pages="all", multiple_tables=True, lattice=True, stream=True)

    if not tables:
        print("⚠️ No tables found. Try lattice=False (stream mode).")
        return []

    # Create output directory if not exists
    os.makedirs(output_dir, exist_ok=True)

    # Save each table separately
    for i, df in enumerate(tables, start=1):
        file_name = os.path.join(output_dir, f"table_{i}.csv")
        df.to_csv(file_name, index=False, encoding="utf-8-sig")
        print(f"✅ Saved: {file_name}")

    return tables


# Example usage
