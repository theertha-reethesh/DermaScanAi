
from modules.ingredient_matcher import match_ingredients

# Sample cosmetic ingredient label
sample_text = """
INGREDIENTS: Aqua, Glycerin, Niacinamide,
Cocamidopropyl Betaine, Parfum, Tocopherol
"""

# Perform ingredient matching
results = match_ingredients(sample_text)

# Display results
print("\n" + "=" * 60)
print("          DERMASCAN AI - INGREDIENT MATCHING")
print("=" * 60)

for item in results:
    print("\n" + "-" * 60)
    print("Detected Ingredient :", item["detected"])
    print("Matched Ingredient  :", item["matched"])
    print("Matching Status     :", item["status"])
    print("Confidence Score    :", str(item["score"]) + "%")
    print("Category            :", item["category"])
    print("Function            :", item["function"])
    print("Potential Concerns  :", item["concerns"])

# Display summary
total = len(results)

exact = sum(
    item["status"] == "Exact match"
    for item in results
)

possible = sum(
    item["status"] == "Possible match - verify"
    for item in results
)

unmatched = sum(
    item["status"] == "Unmatched"
    for item in results
)

print("\n" + "=" * 60)
print("                 ANALYSIS SUMMARY")
print("=" * 60)

print("Total Ingredients  :", total)
print("Exact Matches      :", exact)
print("Possible Matches   :", possible)
print("Unmatched          :", unmatched)

print("=" * 60)
print("Ingredient matching test completed successfully!")
