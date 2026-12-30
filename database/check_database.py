import sqlite3

db_path = "database/ingredients.db"

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

# Count curated ingredients
curated = cursor.execute(
    "SELECT COUNT(*) FROM ingredients"
).fetchone()[0]

# Count reference records
reference = cursor.execute(
    "SELECT COUNT(*) FROM cosmetic_reference"
).fetchone()[0]

# Count unique reference ingredient names
unique_reference = cursor.execute("""
    SELECT COUNT(DISTINCT UPPER(TRIM(inci_name)))
    FROM cosmetic_reference
    WHERE inci_name IS NOT NULL
    AND TRIM(inci_name) != ''
""").fetchone()[0]

print("\n========== DATABASE SUMMARY ==========")
print("Curated ingredients:", curated)
print("Reference records:", reference)
print("Unique reference names:", unique_reference)

print("\n========== SAMPLE INGREDIENTS ==========")

samples = cursor.execute("""
    SELECT inci_name
    FROM cosmetic_reference
    WHERE inci_name IS NOT NULL
    LIMIT 20
""").fetchall()

for index, item in enumerate(samples, start=1):
    print(f"{index}. {item[0]}")

connection.close()