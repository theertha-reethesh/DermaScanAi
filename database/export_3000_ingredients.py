
import sqlite3
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ingredients.db"
OUTPUT_PATH = BASE_DIR / "dermascan_3000_ingredients.csv"

connection = sqlite3.connect(DB_PATH)
connection.row_factory = sqlite3.Row

# Load curated ingredient information.
curated_rows = connection.execute(
    "SELECT * FROM ingredients"
).fetchall()

curated = {
    row["inci_name"].strip().casefold(): dict(row)
    for row in curated_rows
    if row["inci_name"]
}

# Load reference catalogue.
reference_rows = connection.execute(
    "SELECT * FROM cosmetic_reference"
).fetchall()

records = {}

for row in reference_rows:
    item = dict(row)
    name = (item.get("inci_name") or "").strip()

    if not name:
        continue

    key = name.casefold()

    # Prefer the most complete record if duplicate names exist.
    completeness = sum(
        1 for value in item.values()
        if value is not None and str(value).strip()
    )

    if key not in records or completeness > records[key][0]:
        records[key] = (completeness, item)

# Rank records by available information.
ranked = sorted(
    records.values(),
    key=lambda pair: (
        pair[0],
        bool(pair[1].get("function")),
        bool(pair[1].get("cas_no"))
    ),
    reverse=True
)

fieldnames = [
    "inci_name",
    "synonyms",
    "category",
    "function",
    "benefits",
    "potential_concerns",
    "cas_no",
    "ec_no",
    "eu_status_flag",
    "restriction",
    "preservative_max_concentration",
    "annex_ii_prohibited_entry",
    "colorant_conditions_annex_iv",
    "review_cas_also_annex_ii",
    "chem_iupac_description",
    "data_source"
]

count = 0

with open(OUTPUT_PATH, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    for _, reference in ranked:
        name = reference["inci_name"].strip()
        extra = curated.get(name.casefold(), {})

        output = {
            "inci_name": name,
            "synonyms": extra.get("synonyms"),
            "category": extra.get("category"),
            "function": extra.get("function") or reference.get("function"),
            "benefits": extra.get("benefits"),
            "potential_concerns": extra.get("potential_concerns"),
            "cas_no": reference.get("cas_no"),
            "ec_no": reference.get("ec_no"),
            "eu_status_flag": reference.get("eu_status_flag"),
            "restriction": reference.get("restriction"),
            "preservative_max_concentration":
                reference.get("preservative_max_concentration"),
            "annex_ii_prohibited_entry":
                reference.get("annex_ii_prohibited_entry"),
            "colorant_conditions_annex_iv":
                reference.get("colorant_conditions_annex_iv"),
            "review_cas_also_annex_ii":
                reference.get("review_cas_also_annex_ii"),
            "chem_iupac_description":
                reference.get("chem_iupac_description"),
            "data_source": (
                "Curated + Cosmetic Reference"
                if extra else "Cosmetic Reference"
            )
        }

        writer.writerow(output)
        count += 1

        if count == 3000:
            break

connection.close()

print("======================================")
print("DERMASCAN AI DATASET EXPORT")
print("======================================")
print("Records exported:", count)
print("Output file:", OUTPUT_PATH)

if count < 3000:
    print("WARNING: Fewer than 3000 unique records were available.")
