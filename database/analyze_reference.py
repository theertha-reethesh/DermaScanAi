import sqlite3

connection = sqlite3.connect("database/ingredients.db")
cursor = connection.cursor()

# Inspect reference data quality
queries = {
    "Total records": """
        SELECT COUNT(*) FROM cosmetic_reference
    """,
    "Names with missing INCI": """
        SELECT COUNT(*) FROM cosmetic_reference
        WHERE inci_name IS NULL OR TRIM(inci_name) = ''
    """,
    "Names with function information": """
        SELECT COUNT(*) FROM cosmetic_reference
        WHERE function IS NOT NULL AND TRIM(function) != ''
    """,
    "Names with regulatory restrictions": """
        SELECT COUNT(*) FROM cosmetic_reference
        WHERE restriction IS NOT NULL AND TRIM(restriction) != ''
    """,
    "Names with long combined descriptions": """
        SELECT COUNT(*) FROM cosmetic_reference
        WHERE LENGTH(inci_name) > 100
    """,
    "Names containing multiple botanical components": """
        SELECT COUNT(*) FROM cosmetic_reference
        WHERE inci_name LIKE '%/%'
    """
}

print("\n======= REFERENCE DATABASE ANALYSIS =======")

for label, query in queries.items():
    result = cursor.execute(query).fetchone()[0]
    print(f"{label}: {result}")

print("\n======= COMMON INGREDIENT LOOKUPS =======")

test_names = [
    "Aqua",
    "Glycerin",
    "Niacinamide",
    "Salicylic Acid",
    "Hyaluronic Acid",
    "Panthenol",
    "Retinol",
    "Decyl Glucoside",
    "Sodium Lauroyl Lactylate",
    "Aloe Barbadensis Leaf Juice",
    "Tocopherol"
]

for name in test_names:
    result = cursor.execute(
        """
        SELECT inci_name, function
        FROM cosmetic_reference
        WHERE UPPER(TRIM(inci_name)) = UPPER(?)
        LIMIT 1
        """,
        (name,)
    ).fetchone()

    if result:
        print(f"{name}: FOUND | Function: {result[1]}")
    else:
        print(f"{name}: NOT FOUND")

connection.close()