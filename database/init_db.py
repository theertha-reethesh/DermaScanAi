
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ingredients.db"


def create_database():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # 1. Ingredient information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inci_name TEXT NOT NULL UNIQUE,
            synonyms TEXT,
            category TEXT,
            function TEXT,
            benefits TEXT,
            potential_concerns TEXT
        )
    """)

    # 2. User accounts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 3. User-declared sensitivities
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sensitivities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ingredient_name TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # 4. Product scan history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            image_filename TEXT,
            extracted_text TEXT,
            scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # 5. Ingredients identified in each scan
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_ingredients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_id INTEGER NOT NULL,
            ingredient_id INTEGER,
            detected_name TEXT NOT NULL,
            match_status TEXT,
            FOREIGN KEY (scan_id) REFERENCES scans(id),
            FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
        )
    """)

    # Starter ingredient dataset
    ingredients = [
        (
            "Aqua",
            "Water",
            "Base ingredient",
            "Solvent",
            "Helps dissolve other ingredients",
            "No general concern implied by its presence"
        ),
        (
            "Glycerin",
            "Glycerol",
            "Humectant",
            "Attracts and retains moisture",
            "Helps maintain skin hydration",
            "Individual sensitivity may vary"
        ),
        (
            "Niacinamide",
            "Nicotinamide; Vitamin B3",
            "Vitamin",
            "Skin conditioning",
            "Used in formulations for skin conditioning and barrier support",
            "Some individuals may experience irritation"
        ),
        (
            "Hyaluronic Acid",
            "Sodium Hyaluronate",
            "Humectant",
            "Moisturising",
            "Helps attract and retain moisture",
            "Individual formulation and tolerance matter"
        ),
        (
            "Salicylic Acid",
            "BHA; 2-Hydroxybenzoic Acid",
            "Exfoliating agent",
            "Skin exfoliation",
            "Used to exfoliate the skin",
            "May cause dryness or irritation in some users"
        ),
        (
            "Glycolic Acid",
            "AHA; Hydroxyacetic Acid",
            "Exfoliating agent",
            "Chemical exfoliation",
            "Helps remove dead skin cells",
            "May increase irritation and sun sensitivity"
        ),
        (
            "Retinol",
            "Vitamin A1",
            "Retinoid",
            "Skin conditioning",
            "Used in formulations targeting skin texture and appearance",
            "May cause irritation; pregnancy-related precautions should be considered"
        ),
        (
            "Tocopherol",
            "Vitamin E",
            "Antioxidant",
            "Antioxidant and skin conditioning",
            "Helps protect formulation ingredients from oxidation",
            "Individual sensitivity may vary"
        ),
        (
            "Dimethicone",
            "Polydimethylsiloxane",
            "Silicone",
            "Skin protectant and conditioning",
            "Forms a protective, smoothing film",
            "Suitability depends on the individual and formulation"
        ),
        (
            "Fragrance",
            "Parfum; Perfume",
            "Fragrance",
            "Adds scent",
            "Provides fragrance to cosmetic products",
            "Can trigger sensitivity or irritation in some individuals"
        ),
        (
            "Phenoxyethanol",
            "2-Phenoxyethanol",
            "Preservative",
            "Helps prevent microbial growth",
            "Helps maintain product preservation",
            "Some individuals may experience sensitivity"
        ),
        (
            "Cocamidopropyl Betaine",
            "CAPB",
            "Surfactant",
            "Cleansing and foaming",
            "Helps remove dirt and oils",
            "May cause contact sensitivity in some individuals"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO ingredients
        (inci_name, synonyms, category, function, benefits,
         potential_concerns)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ingredients)

    connection.commit()

    # Display database information
    cursor.execute("SELECT COUNT(*) FROM ingredients")
    total = cursor.fetchone()[0]

    print("DermaScan AI database initialized successfully!")
    print("Database location:", DB_PATH)
    print("Tables created: 5")
    print("Ingredients available:", total)

    connection.close()


if __name__ == "__main__":
    create_database()
