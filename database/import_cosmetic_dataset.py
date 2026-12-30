
import sqlite3
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ingredients.db"
CSV_PATH = BASE_DIR / "data" / "raw" / "cosmetic_ingredients_clean.csv"

def clean(value):
    if value is None:
        return None
    value = value.strip()
    return value if value else None

def import_dataset():
    if not CSV_PATH.exists():
        print("ERROR: CSV file not found:", CSV_PATH)
        return

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cosmetic_reference (
                inci_name TEXT PRIMARY KEY COLLATE NOCASE,
                cas_no TEXT,
                ec_no TEXT,
                function TEXT,
                eu_status_flag TEXT,
                restriction TEXT,
                preservative_max_concentration TEXT,
                shares_cas_with TEXT,
                annex_ii_prohibited_entry TEXT,
                colorant_conditions_annex_iv TEXT,
                review_cas_also_annex_ii TEXT,
                chem_iupac_description TEXT
            )
        """)

        inserted = 0

        with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            required = {"INCI name", "Function"}
            if not required.issubset(reader.fieldnames or []):
                raise ValueError("CSV is missing required columns.")

            for row in reader:
                inci_name = clean(row.get("INCI name"))

                if not inci_name:
                    continue

                cursor.execute("""
                    INSERT INTO cosmetic_reference (
                        inci_name,
                        cas_no,
                        ec_no,
                        function,
                        eu_status_flag,
                        restriction,
                        preservative_max_concentration,
                        shares_cas_with,
                        annex_ii_prohibited_entry,
                        colorant_conditions_annex_iv,
                        review_cas_also_annex_ii,
                        chem_iupac_description
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(inci_name) DO UPDATE SET
                        cas_no = excluded.cas_no,
                        ec_no = excluded.ec_no,
                        function = excluded.function,
                        eu_status_flag = excluded.eu_status_flag,
                        restriction = excluded.restriction,
                        preservative_max_concentration =
                            excluded.preservative_max_concentration,
                        shares_cas_with = excluded.shares_cas_with,
                        annex_ii_prohibited_entry =
                            excluded.annex_ii_prohibited_entry,
                        colorant_conditions_annex_iv =
                            excluded.colorant_conditions_annex_iv,
                        review_cas_also_annex_ii =
                            excluded.review_cas_also_annex_ii,
                        chem_iupac_description =
                            excluded.chem_iupac_description
                """, (
                    inci_name,
                    clean(row.get("CAS No")),
                    clean(row.get("EC No")),
                    clean(row.get("Function")),
                    clean(row.get("EU status flag")),
                    clean(row.get("Restriction")),
                    clean(row.get("Preservative max concentration (Annex V)")),
                    clean(row.get("Shares CAS with")),
                    clean(row.get("Annex II prohibited entry")),
                    clean(row.get("Colorant conditions (Annex IV)")),
                    clean(row.get("Review: CAS also in Annex II")),
                    clean(row.get("Chem/IUPAC Name / Description"))
                ))

                inserted += 1

        connection.commit()

        total = cursor.execute(
            "SELECT COUNT(*) FROM cosmetic_reference"
        ).fetchone()[0]

        curated = cursor.execute(
            "SELECT COUNT(*) FROM ingredients"
        ).fetchone()[0]

        print("=" * 50)
        print("DERMASCAN AI - COSMETIC REFERENCE IMPORT")
        print("=" * 50)
        print("Rows processed       :", inserted)
        print("Reference ingredients:", total)
        print("Curated ingredients  :", curated)
        print("Import completed successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    import_dataset()
