"""Write static/recipes.json: every browser-planner recipe with its diet and season.

Used by the bundle's recipe finder in the member app. Run after changing recipes:
    python3 export_recipes.py
"""
import json
import os
import re

from build_fitness import EDITIONS, RECIPES, SEASONS
from extra_recipes import EXTRA

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "static", "recipes.json")
DIET_LABEL = {"vegetarian": "Vegetarian", "vegan": "Vegan", "meat": "Meat"}


def main():
    items = []
    for diet in ("vegetarian", "vegan", "meat"):
        for season in SEASONS:
            for i, r in enumerate(RECIPES[diet][season] + EXTRA[diet][season]):
                steps = [x.strip() for x in re.split(r"(?<=[.!?])\s+", r["method"]) if x.strip()]
                items.append({
                    "id": f"{diet}-{season.lower()}-{i}",
                    "name": r["name"], "diet": DIET_LABEL[diet], "season": season,
                    "kcal": r["kcal"], "p": r["p"], "c": r["c"], "f": r["f"],
                    "ing": r["ing"], "steps": steps,
                })
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, indent=1)
    print(f"Wrote {len(items)} recipes to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
