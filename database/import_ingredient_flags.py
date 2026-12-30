
import csv
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "raw" / "ingredient-flags.csv"
DB_PATH = BASE_DIR / "database" / "ingredients.db"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create a separate table. Existing ingredients are not modified.
cursor.execute("""
CREATE TABLE IF NOT EXISTS ingredient_flags (
    inci_name TEXT PRIMARY KEY COLLATE NOCASE,
    display_name TEXT,
    function TEXT,
    is_active INTEGER,
    fa_trigger REAL,
    comedogenic REAL,
    fragrance INTEGER,
    eu_allergen INTEGER,
    alcohol_type TEXT,
    pregnancy_caution INTEGER,
    product_count INTEGER
)
""")

def number(value, integer=False):
    if value is None or value.strip() == "":
        return None
    return int(float(value)) if integer else float(value)

imported = 0

with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    required = {
        "inci_name", "display_name", "function", "is_active",
        "fa_trigger", "comedogenic", "fragrance", "eu_allergen",
        "alcohol_type", "pregnancy_caution", "product_count"
    }

    if not required.issubset(set(reader.fieldnames or [])):
        raise ValueError("CSV is missing one or more required columns.")

    for row in reader:
        inci = (row["inci_name"] or "").strip()

        if not inci:
            continue

        cursor.execute("""
        INSERT INTO ingredient_flags (
            inci_name, display_name, function, is_active,
            fa_trigger, comedogenic, fragrance, eu_allergen,
            alcohol_type, pregnancy_caution, product_count
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(inci_name) DO UPDATE SET
            display_name = excluded.display_name,
            function = excluded.function,
            is_active = excluded.is_active,
            fa_trigger = excluded.fa_trigger,
            comedogenic = excluded.comedogenic,
            fragrance = excluded.fragrance,
            eu_allergen = excluded.eu_allergen,
            alcohol_type = excluded.alcohol_type,
            pregnancy_caution = excluded.pregnancy_caution,
            product_count = excluded.product_count
        """, (
            inci,
            row["display_name"],
            row["function"],
            number(row["is_active"], True),
            number(row["fa_trigger"]),
            number(row["comedogenic"]),
            number(row["fragrance"], True),
            number(row["eu_allergen"], True),
            row["alcohol_type"],
            number(row["pregnancy_caution"], True),
            number(row["product_count"], True)
        ))

        imported += 1

conn.commit()

# Verify imported records and existing curated records
flags_count = cursor.execute(
    "SELECT COUNT(*) FROM ingredient_flags"
).fetchone()[0]

curated_count = cursor.execute(
    "SELECT COUNT(*) FROM ingredients"
).fetchone()[0]

print("\n====================================")
print(" DER MASCAN AI - DATABASE IMPORT")
print("====================================")
print(f"CSV records processed: {imported}")
print(f"Ingredient flags records: {flags_count}")
print(f"Original curated ingredients: {curated_count}")
print("====================================")

conn.close()
