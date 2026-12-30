from modules.ingredient_matcher import split_ingredients

sample = """
INGREDIENTS
Aqua, Decyl Glucoside, Sodium Lauroyl Lactylate,
Prunus Amygdalus Dulcis {Sweet Almond) Oil,
Argania Spinosa (Argan) Kernel Oil,
Rosa Canina (Dog Rose) Fruit Oil,
Sodium Chloride, Citric Acid, Linalool
"""

# Remove heading for this isolated splitter test.
sample = sample.replace("INGREDIENTS", "", 1)

ingredients = split_ingredients(sample)

print("\n======= SPLITTER TEST =======")
print("Total ingredients:", len(ingredients))

for i, ingredient in enumerate(ingredients, start=1):
    print(f"{i}. {ingredient}") 