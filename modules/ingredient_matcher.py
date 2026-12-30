
import sqlite3
import re
from pathlib import Path

from rapidfuzz import process, fuzz


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ingredients.db"


# --------------------------------------------------
# 1. TEXT NORMALIZATION
# --------------------------------------------------

def normalize(text):
    text = (text or "").lower().strip()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return " ".join(text.split())


# --------------------------------------------------
# 2. VERIFIED OCR CORRECTIONS
# --------------------------------------------------

def correct_ocr_text(text):

    text = re.sub(
        r"\bGlycenn\b",
        "Glycerin",
        text,
        flags=re.IGNORECASE
    )

    corrections = [
        (r"Cetyi\s+Alco-\s*hol", "Cetyl Alcohol"),
        (r"Borage Seed Ol\b", "Borage Seed Oil"),
        (r"Sodum Ascorby!\s*Phosphate",
         "Sodium Ascorbyl Phosphate"),
        (r"Shea Bauer", "Shea Butter"),
        (r"Aloe Vera Gal", "Aloe Vera Gel"),
        (r"Tocophery\|\s*Acetate", "Tocopheryl Acetate"),
        (r"wal Edtythexy!\s*Glycerin", "Ethylhexylglycerin"),
        (r"Polyquotemé unl0", "Polyquaternium-10"),
        (r"Cocomidopropy Betaine", "Cocamidopropyl Betaine"),
        (r"Propylene Glycof", "Propylene Glycol"),
        (r"Phytantridl", "Phytantriol"),
    ]

    for wrong, correct in corrections:
        text = re.sub(
            wrong,
            correct,
            text,
            flags=re.IGNORECASE
        )

    text = re.sub(
        r"\bNiacinamde\b",
        "Niacinamide",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"Pantheno!",
        "Panthenol",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\bDecyl Glucosid\b",
        "Decyl Glucoside",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"\bSodium Ascorbyl Phosphat\b",
        "Sodium Ascorbyl Phosphate",
        text,
        flags=re.IGNORECASE
    )

    return text


# --------------------------------------------------
# 3. SPLIT INGREDIENTS WITHOUT BREAKING PARENTHESES
# --------------------------------------------------



def split_ingredients(text):

    parts = []
    current = []
    bracket_stack = []

    opening_brackets = {
        "(": ")",
        "[": "]",
        "{": "}"
    }

    closing_brackets = {
        ")": "(",
        "]": "[",
        "}": "{"
    }

    text = str(text)

    for char in text:

        if char in opening_brackets:
            bracket_stack.append(char)

        elif char in closing_brackets:

            if (
                bracket_stack
                and bracket_stack[-1] == closing_brackets[char]
            ):
                bracket_stack.pop()

            elif bracket_stack:
                # Recover from mismatched OCR brackets.
                bracket_stack.pop()

        # Commas and semicolons remain the main separators.
        # Full stops are separators only outside brackets.
        should_split = (
            char in ",;"
            or (
                char == "."
                and not bracket_stack
            )
        )

        if should_split and not bracket_stack:

            item = "".join(current).strip(" .;:\n\t|*")

            if item:
                parts.append(item)

            current = []

        else:
            current.append(char)

    final_item = "".join(current).strip(" .;:\n\t|*")

    if final_item:
        parts.append(final_item)

    return parts

# --------------------------------------------------
# 4. LOAD ALL THREE DATABASE TABLES
# --------------------------------------------------

def load_databases():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:

        curated_rows = connection.execute(
            "SELECT * FROM ingredients"
        ).fetchall()

        reference_rows = connection.execute(
            "SELECT * FROM cosmetic_reference"
        ).fetchall()

        flag_rows = connection.execute(
            "SELECT * FROM ingredient_flags"
        ).fetchall()

    finally:
        connection.close()

    curated = {}
    reference = {}
    flags = {}

    # Curated ingredient names and synonyms
    for row in curated_rows:

        name = normalize(row["inci_name"])

        if name:
            curated[name] = row

        synonyms = row["synonyms"] or ""

        for synonym in synonyms.split(";"):

            synonym = normalize(synonym)

            if synonym:
                curated[synonym] = row

    # Cosmetic reference catalogue
    for row in reference_rows:

        name = normalize(row["inci_name"])

        if name:
            reference[name] = row

    # Additional ingredient properties
    for row in flag_rows:

        name = normalize(row["inci_name"])

        if name:
            flags[name] = dict(row)

    return curated, reference, flags


# --------------------------------------------------
# 5. GENERATE POSSIBLE INGREDIENT NAMES
# --------------------------------------------------

def get_candidate_names(item):

    candidates = [normalize(item)]

    # Remove parenthetical descriptions
    without_parentheses = re.sub(
        r"\([^)]*\)",
        "",
        item
    )

    candidates.append(normalize(without_parentheses))

    # Safe names that may appear inside parentheses
    safe_aliases = {
        "aqua",
        "eau",
        "parfum",
        "fragrance",
        "tocopheryl acetate"
    }

    parenthetical_names = re.findall(
        r"\(([^)]*)\)",
        item
    )

    for name in parenthetical_names:
        normalized_name = normalize(name)

        if normalized_name in safe_aliases:
            candidates.append(normalized_name)

    # Explicit common-name to INCI-name mappings
    explicit_aliases = {
        "purified water": "water",
        "disodium edetate": "disodium edta",
        "vitamin e acetate": "tocopheryl acetate",
        "argan oil": "argania spinosa kernel oil"
    }

    normalized_item = normalize(item)

    if normalized_item in explicit_aliases:
        candidates.append(
            normalize(explicit_aliases[normalized_item])
        )

    # Existing verified botanical mappings
    botanical_aliases = {
        "safflower seed oil":
            "carthamus tinctorius seed oil",

        "jojoba seed oil":
            "simmondsia chinensis seed oil",

        "borage seed oil":
            "borago officinalis seed oil",

        "shea butter":
            "butyrospermum parkii butter"
    }

    for common_name, inci_name in botanical_aliases.items():

        if common_name in normalized_item:
            candidates.append(normalize(inci_name))

    return list(dict.fromkeys(
        name for name in candidates if name
    ))


# --------------------------------------------------
# 6. BUILD RESULT
# --------------------------------------------------

def build_result(
    detected,
    matched,
    status,
    score,
    category,
    function,
    concerns,
    source,
    regulatory=None,
    ingredient_flags=None
):

    return {
        "detected": detected,
        "matched": matched,
        "status": status,
        "score": score,
        "category": category,
        "function": function,
        "concerns": concerns,
        "source": source,
        "regulatory": regulatory or {},
        "ingredient_flags": ingredient_flags or {}
    }


# --------------------------------------------------
# 7. EXTRACT REGULATORY INFORMATION
# --------------------------------------------------

def get_regulatory(row):

    if row is None:
        return {}

    return {
        "eu_status_flag": row["eu_status_flag"],
        "restriction": row["restriction"],
        "preservative_max_concentration":
            row["preservative_max_concentration"],
        "annex_ii_prohibited_entry":
            row["annex_ii_prohibited_entry"],
        "colorant_conditions_annex_iv":
            row["colorant_conditions_annex_iv"]
    }


# --------------------------------------------------
# 8. GET ADDITIONAL INGREDIENT FLAGS
# --------------------------------------------------

def get_ingredient_flags(ingredient_name, flags):

    if not ingredient_name:
        return {}

    normalized_name = normalize(ingredient_name)

    return flags.get(normalized_name, {})


# --------------------------------------------------
# 9. FUZZY MATCHING HELPER
# --------------------------------------------------

def get_best_match(candidates, choices, threshold):

    best = None

    for candidate in candidates:

        if len(candidate) < 5:
            continue

        match = process.extractOne(
            candidate,
            choices,
            scorer=fuzz.ratio,
            score_cutoff=threshold
        )

        if match and (
            best is None or match[1] > best[1]
        ):
            best = match

    return best


# --------------------------------------------------
# 10. MAIN INGREDIENT MATCHING FUNCTION
# --------------------------------------------------

def match_ingredients(extracted_text):

    if not extracted_text or not extracted_text.strip():
        return []

    # Load all three databases
    curated, reference, flags = load_databases()

    if not curated and not reference:
        return []

    # Correct known OCR errors
    extracted_text = correct_ocr_text(extracted_text)

    # Remove INGREDIENTS heading
    extracted_text = re.sub(
        r"^\s*INGREDIENTS?\s*:?\s*",
        "",
        extracted_text,
        count=1,
        flags=re.IGNORECASE
    )

    # Preserve remaining text
    extracted_text = extracted_text.replace("\n", " ")

    # Split ingredient list
    parts = split_ingredients(extracted_text)

    results = []
    seen = set()

    # Prepare fuzzy-search lists only once
    curated_names = list(curated.keys())

    reference_fuzzy_names = [
        name
        for name, row in reference.items()
        if (
            7 <= len(name) <= 80
            and "/" not in row["inci_name"]
            and "(" not in row["inci_name"]
            and ")" not in row["inci_name"]
        )
    ]

    # Process each detected ingredient
    for item in parts:

        normalized_item = normalize(item)

        if not normalized_item or normalized_item in seen:
            continue

        seen.add(normalized_item)

        candidates = get_candidate_names(item)

        matched_curated = None
        matched_reference = None
        matched_name = None

        # ------------------------------------------
        # 1. EXACT CURATED DATABASE MATCHING
        # ------------------------------------------

        for candidate in candidates:

            if candidate in curated:

                matched_curated = curated[candidate]
                matched_name = matched_curated["inci_name"]

                break

        # ------------------------------------------
        # 2. EXACT REFERENCE CATALOGUE MATCHING
        # ------------------------------------------

        if matched_curated is None:

            for candidate in candidates:

                if candidate in reference:

                    matched_reference = reference[candidate]
                    matched_name = matched_reference["inci_name"]

                    break

        # ------------------------------------------
        # 3. EXACT CURATED MATCH RESULT
        # ------------------------------------------

        if matched_curated is not None:

            ref = reference.get(normalize(matched_name))

            regulatory = get_regulatory(ref)

            ingredient_flags = get_ingredient_flags(
                matched_name,
                flags
            )

            results.append(build_result(
                detected=item,
                matched=matched_name,
                status="Exact match",
                score=100,
                category=matched_curated["category"],
                function=matched_curated["function"],
                concerns=matched_curated["potential_concerns"],
                source="Curated database",
                regulatory=regulatory,
                ingredient_flags=ingredient_flags
            ))

            continue

        # ------------------------------------------
        # 4. EXACT REFERENCE MATCH RESULT
        # ------------------------------------------

        if matched_reference is not None:

            ingredient_flags = get_ingredient_flags(
                matched_name,
                flags
            )

            results.append(build_result(
                detected=item,
                matched=matched_name,
                status="Exact match",
                score=100,
                category="Reference catalogue",
                function=matched_reference["function"] or
                    "Function not specified",
                concerns="No curated concern information available",
                source="Cosmetic reference catalogue",
                regulatory=get_regulatory(matched_reference),
                ingredient_flags=ingredient_flags
            ))

            continue

        # ------------------------------------------
        # 5. FUZZY CURATED DATABASE MATCHING
        # ------------------------------------------

        possible_match = get_best_match(
            candidates,
            curated_names,
            92
        )

        possible_source = None

        if possible_match:
            possible_source = "curated"

        # ------------------------------------------
        # 6. FUZZY REFERENCE CATALOGUE MATCHING
        # ------------------------------------------

        if possible_match is None:

            possible_match = get_best_match(
                candidates,
                reference_fuzzy_names,
                94
            )

            if possible_match:
                possible_source = "reference"

        # ------------------------------------------
        # 7. DISPLAY CURATED FUZZY SUGGESTION
        # ------------------------------------------

        if possible_match and possible_source == "curated":

            matched_row = curated[possible_match[0]]

            ref = reference.get(
                normalize(matched_row["inci_name"])
            )

            ingredient_flags = get_ingredient_flags(
                matched_row["inci_name"],
                flags
            )

            results.append(build_result(
                detected=item,
                matched=matched_row["inci_name"],
                status="Possible match - verify",
                score=round(possible_match[1], 2),
                category=matched_row["category"],
                function=matched_row["function"],
                concerns=matched_row["potential_concerns"],
                source="Curated database - fuzzy suggestion",
                regulatory=get_regulatory(ref),
                ingredient_flags=ingredient_flags
            ))

        # ------------------------------------------
        # 8. DISPLAY REFERENCE FUZZY SUGGESTION
        # ------------------------------------------

        elif possible_match and possible_source == "reference":

            matched_row = reference[possible_match[0]]

            ingredient_flags = get_ingredient_flags(
                matched_row["inci_name"],
                flags
            )

            results.append(build_result(
                detected=item,
                matched=matched_row["inci_name"],
                status="Possible match - verify",
                score=round(possible_match[1], 2),
                category="Reference catalogue",
                function=matched_row["function"] or
                    "Function not specified",
                concerns="No curated concern information available",
                source="Cosmetic reference catalogue - fuzzy suggestion",
                regulatory=get_regulatory(matched_row),
                ingredient_flags=ingredient_flags
            ))

        # ------------------------------------------
        # 9. UNMATCHED INGREDIENT
        # ------------------------------------------

        else:

            results.append(build_result(
                detected=item,
                matched="Not found",
                status="Unmatched",
                score=0,
                category="Unknown",
                function="Not available",
                concerns="Ingredient information unavailable",
                source="Not identified"
            ))

    return results
