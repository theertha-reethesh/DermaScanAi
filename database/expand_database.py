
import sqlite3
from pathlib import Path


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ingredients.db"


# --------------------------------------------------
# NEW INGREDIENT DATA
# Format:
# INCI name, synonyms, category, function, benefits,
# potential concerns
# --------------------------------------------------

new_ingredients = [

    (
        "Coco-Caprylate/Caprate",
        "",
        "Emollient",
        "Skin conditioning",
        "Helps soften and smooth the skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Isononyl Isononanoate",
        "",
        "Emollient",
        "Skin conditioning",
        "Provides a smooth skin feel.",
        "Individual sensitivities are possible."
    ),

    (
        "Cocos Nucifera Oil",
        "Coconut Oil",
        "Plant Oil",
        "Emollient and skin conditioning",
        "Helps soften and condition the skin.",
        "May not suit every skin type."
    ),

    (
        "Cetearyl Alcohol",
        "",
        "Fatty Alcohol",
        "Emollient and emulsifier",
        "Helps soften skin and stabilize formulations.",
        "Generally used as a conditioning ingredient; individual sensitivities are possible."
    ),

    (
        "Glyceryl Stearate",
        "",
        "Emulsifier",
        "Emulsifying and skin conditioning",
        "Helps combine oil and water phases.",
        "Individual sensitivities are possible."
    ),

    (
        "Cetearyl Ethylhexanoate",
        "",
        "Emollient",
        "Skin conditioning",
        "Provides softness and a smooth texture.",
        "Individual sensitivities are possible."
    ),

    (
        "Cetearyl Olivate",
        "",
        "Emulsifier",
        "Emulsifying and skin conditioning",
        "Helps stabilize emulsions and condition skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Coconut Alkanes",
        "",
        "Emollient",
        "Skin conditioning",
        "Helps improve skin feel and softness.",
        "Individual sensitivities are possible."
    ),

    (
        "Sorbitan Olivate",
        "",
        "Emulsifier",
        "Emulsifying",
        "Helps stabilize oil and water mixtures.",
        "Individual sensitivities are possible."
    ),

    (
        "Gossypium Herbaceum Seed Oil",
        "Cottonseed Oil",
        "Plant Oil",
        "Emollient",
        "Helps soften and condition skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Hydrolyzed Caesalpinia Spinosa Gum",
        "",
        "Film Former",
        "Skin conditioning and film forming",
        "Helps form a conditioning film on the skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Caesalpinia Spinosa Gum",
        "",
        "Plant-derived Polymer",
        "Thickening and film forming",
        "Helps improve product texture and consistency.",
        "Individual sensitivities are possible."
    ),

    (
        "Momordica Charantia Fruit Extract",
        "Bitter Melon Fruit Extract",
        "Plant Extract",
        "Skin conditioning",
        "Used as a botanical skin-conditioning ingredient.",
        "Botanical extracts may cause individual sensitivities."
    ),

    (
        "Hesperidin Methyl Chalcone",
        "",
        "Skin Conditioning Agent",
        "Skin conditioning",
        "Used in cosmetic formulations for skin conditioning.",
        "Individual sensitivities are possible."
    ),

    (
        "Phospholipids",
        "",
        "Lipid",
        "Emulsifying and skin conditioning",
        "Help support formulation stability and skin conditioning.",
        "Individual sensitivities are possible."
    ),

    (
        "Beta-Sitosterol",
        "",
        "Plant-derived Lipid",
        "Skin conditioning",
        "Helps condition and soften the skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Lactobacillus Ferment",
        "",
        "Ferment",
        "Skin conditioning",
        "Used as a cosmetic conditioning ingredient.",
        "Ferment-derived ingredients may cause individual sensitivities."
    ),

    (
        "sh-Polypeptide-69",
        "",
        "Peptide",
        "Skin conditioning",
        "Used as a peptide-based cosmetic ingredient.",
        "Ingredient-specific evidence and formulation context should be checked."
    ),

    (
        "Acetyl Hexapeptide-8",
        "Argireline",
        "Peptide",
        "Skin conditioning",
        "Used in cosmetic formulations targeting the appearance of expression lines.",
        "Individual sensitivities are possible."
    ),

    (
        "Dipeptide-2",
        "",
        "Peptide",
        "Skin conditioning",
        "Used in cosmetic skin-conditioning formulations.",
        "Individual sensitivities are possible."
    ),

    (
        "Palmitoyl Tetrapeptide-7",
        "",
        "Peptide",
        "Skin conditioning",
        "Used in cosmetic skin-conditioning formulations.",
        "Individual sensitivities are possible."
    ),

    (
        "Sodium Acetylated Hyaluronate",
        "",
        "Humectant",
        "Moisturizing and skin conditioning",
        "Helps condition skin and support moisture retention.",
        "Individual sensitivities are possible."
    ),

    (
        "Glycine Soja Oil",
        "Soybean Oil",
        "Plant Oil",
        "Emollient",
        "Helps soften and condition skin.",
        "Consider individual sensitivities to soy-derived ingredients."
    ),

    (
        "Squalene",
        "",
        "Emollient",
        "Skin conditioning",
        "Helps soften and condition the skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Caprylyl Glycol",
        "",
        "Humectant",
        "Skin conditioning and formulation support",
        "Helps condition skin and support product preservation.",
        "Individual sensitivities are possible."
    ),

    (
        "Sodium Stearoyl Glutamate",
        "",
        "Emulsifier",
        "Emulsifying and skin conditioning",
        "Helps stabilize cosmetic emulsions.",
        "Individual sensitivities are possible."
    ),

    (
        "Steareth-20",
        "",
        "Surfactant",
        "Emulsifying",
        "Helps combine ingredients in cosmetic formulations.",
        "Individual sensitivities are possible."
    ),

    (
        "Pullulan",
        "",
        "Film Former",
        "Film forming and skin conditioning",
        "Helps form a smooth film on the skin.",
        "Individual sensitivities are possible."
    ),

    (
        "Xanthan Gum",
        "",
        "Thickener",
        "Viscosity control",
        "Improves product texture and consistency.",
        "Individual sensitivities are possible."
    ),

    (
        "Disodium EDTA",
        "",
        "Chelating Agent",
        "Stabilizing",
        "Helps improve formulation stability.",
        "Individual sensitivities are possible."
    ),

    (
        "Ascorbyl Palmitate",
        "",
        "Antioxidant",
        "Antioxidant and skin conditioning",
        "Helps protect the formulation against oxidation.",
        "Individual sensitivities are possible."
    ),

    (
        "Sodium Citrate",
        "",
        "Buffering Agent",
        "pH adjustment",
        "Helps maintain product pH.",
        "Individual sensitivities are possible."
    ),

    (
        "Carbomer",
        "",
        "Thickener",
        "Viscosity control",
        "Helps create gel-like textures and stabilize formulations.",
        "Individual sensitivities are possible."
    ),

    (
        "Ethylhexylglycerin",
        "",
        "Skin Conditioning Agent",
        "Skin conditioning and preservative support",
        "Helps condition skin and support preservation systems.",
        "Individual sensitivities are possible."
    )
]


# --------------------------------------------------
# INSERT INGREDIENTS WITHOUT DUPLICATES
# --------------------------------------------------

def expand_database():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    added = 0
    skipped = 0

    try:

        for ingredient in new_ingredients:

            inci_name = ingredient[0]

            # Check whether the ingredient already exists
            existing = cursor.execute(
                """
                SELECT id
                FROM ingredients
                WHERE LOWER(inci_name) = LOWER(?)
                """,
                (inci_name,)
            ).fetchone()

            if existing:
                skipped += 1
                continue

            cursor.execute(
                """
                INSERT INTO ingredients (
                    inci_name,
                    synonyms,
                    category,
                    function,
                    benefits,
                    potential_concerns
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ingredient
            )

            added += 1

        connection.commit()

        total = cursor.execute(
            "SELECT COUNT(*) FROM ingredients"
        ).fetchone()[0]

        print("\n" + "=" * 50)
        print("       DERMASCAN AI - DATABASE EXPANSION")
        print("=" * 50)

        print("New ingredients added :", added)
        print("Existing entries      :", skipped)
        print("Total ingredients     :", total)

        print("=" * 50)
        print("Database expansion completed successfully!")

    except Exception:

        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    expand_database()
