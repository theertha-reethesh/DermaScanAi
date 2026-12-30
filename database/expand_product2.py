
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "ingredients.db"

# Ingredients transcribed from Product 2's original label.
# Existing canonical names will be skipped automatically.
ingredients = [
    ("Water", "Aqua; Eau", "Solvent", "Solvent and base ingredient", "Helps dissolve other ingredients", "No specific concern recorded"),
    ("Sodium C14-16 Olefin Sulfonate", "", "Surfactant", "Cleansing and foaming agent", "Helps remove oil and dirt", "May cause irritation or dryness in some users"),
    ("Cocamidopropyl Betaine", "", "Surfactant", "Cleansing and foam-boosting agent", "Supports cleansing", "May cause sensitivity in some users"),
    ("Polyquaternium-7", "", "Conditioning Agent", "Hair conditioning agent", "Helps improve hair feel", "No specific concern recorded"),
    ("Cocamide MIPA", "", "Surfactant", "Foam stabilizing and cleansing agent", "Supports foam formation", "No specific concern recorded"),
    ("Glycol Stearate", "", "Emollient", "Opacifying and conditioning agent", "Contributes to product texture", "No specific concern recorded"),
    ("Polyquaternium-10", "", "Conditioning Agent", "Hair conditioning agent", "Helps reduce static and improve manageability", "No specific concern recorded"),
    ("Panthenol", "Provitamin B5", "Humectant", "Moisturizing and conditioning agent", "Helps retain moisture", "No specific concern recorded"),
    ("Propylene Glycol", "", "Humectant", "Solvent and moisture-retaining agent", "Helps retain moisture", "May cause irritation in some users"),
    ("Mentha Piperita Oil", "Peppermint Oil", "Essential Oil", "Fragrance and conditioning ingredient", "Provides fragrance", "May cause sensitivity in some users"),
    ("Rosmarinus Officinalis Leaf Oil", "Rosemary Leaf Oil", "Essential Oil", "Fragrance ingredient", "Provides fragrance", "May cause sensitivity in some users"),
    ("Disodium EDTA", "", "Chelating Agent", "Stabilizing agent", "Helps maintain product stability", "No specific concern recorded"),
    ("Phytantriol", "", "Conditioning Agent", "Hair conditioning ingredient", "Helps improve hair feel", "No specific concern recorded"),
    ("Orbignya Oleifera Seed Oil", "Babassu Oil", "Plant Oil", "Emollient", "Helps soften hair and skin", "May cause individual sensitivity"),
    ("Zingiber Officinale Root Oil", "Ginger Root Oil", "Essential Oil", "Fragrance ingredient", "Provides fragrance", "May cause sensitivity in some users"),
    ("Equisetum Arvense Extract", "Horsetail Extract", "Plant Extract", "Conditioning ingredient", "Used as a botanical extract", "No specific concern recorded"),
    ("Lawsonia Inermis Extract", "Henna Extract", "Plant Extract", "Conditioning ingredient", "Used as a botanical extract", "May cause individual sensitivity"),
    ("Rosmarinus Officinalis Leaf Extract", "Rosemary Leaf Extract", "Plant Extract", "Antioxidant and conditioning ingredient", "Used as a botanical extract", "May cause individual sensitivity"),
    ("Anthemis Nobilis Flower Extract", "Chamomile Extract; Roman Chamomile Extract", "Plant Extract", "Skin-conditioning ingredient", "Used as a botanical extract", "May cause sensitivity in some users"),
    ("Symphytum Officinale Leaf Extract", "Comfrey Leaf Extract", "Plant Extract", "Skin-conditioning ingredient", "Used as a botanical extract", "No specific concern recorded"),
    ("Humulus Lupulus Extract", "Hops Extract", "Plant Extract", "Conditioning ingredient", "Used as a botanical extract", "May cause individual sensitivity"),
    ("Urtica Dioica Extract", "Nettle Extract", "Plant Extract", "Conditioning ingredient", "Used as a botanical extract", "May cause individual sensitivity"),
    ("Honey", "", "Humectant", "Moisturizing ingredient", "Helps retain moisture", "May cause sensitivity in some users"),
    ("Ricinus Communis Seed Oil", "Castor Seed Oil; Castor Oil", "Plant Oil", "Emollient", "Helps soften hair and skin", "May cause individual sensitivity"),
    ("Benzoic Acid", "", "Preservative", "Preservative and pH-related ingredient", "Helps protect product from microbial growth", "May cause irritation in some users"),
    ("Glycereth-2 Cocoate", "", "Emollient", "Emollient and surfactant-related ingredient", "Helps improve product texture", "No specific concern recorded"),
]

connection = sqlite3.connect(DB_PATH)

try:
    cursor = connection.cursor()

    existing = {
        row[0].strip().lower()
        for row in cursor.execute(
            "SELECT inci_name FROM ingredients"
        ).fetchall()
    }

    added = 0
    skipped = 0

    for item in ingredients:
        inci_name = item[0]

        if inci_name.strip().lower() in existing:
            skipped += 1
            continue

        cursor.execute("""
            INSERT INTO ingredients (
                inci_name,
                synonyms,
                category,
                function,
                benefits,
                potential_concerns
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, item)

        existing.add(inci_name.strip().lower())
        added += 1

    connection.commit()

    total = cursor.execute(
        "SELECT COUNT(*) FROM ingredients"
    ).fetchone()[0]

    print("=" * 45)
    print("DERMASCAN AI - PRODUCT 2 DATABASE EXPANSION")
    print("=" * 45)
    print("New ingredients added :", added)
    print("Existing entries      :", skipped)
    print("Total ingredients     :", total)
    print("Database expansion completed!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
