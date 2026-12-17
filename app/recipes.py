from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DATA_PATH = Path(__file__).resolve().parent / "data" / "recipes.json"
with DATA_PATH.open("r", encoding="utf-8") as handle:
    RECIPES: list[dict[str, Any]] = json.load(handle)

ALIASES = {
    "garbanzo beans": "chickpeas",
    "garbanzo": "chickpeas",
    "chickpea": "chickpeas",
    "black bean": "black beans",
    "white bean": "white beans",
    "tomatoes": "tomato",
    "eggs": "eggs",
    "egg": "eggs",
    "bell peppers": "bell pepper",
    "capsicum": "bell pepper",
    "scallions": "green onion",
    "spring onion": "green onion",
    "spring onions": "green onion",
    "courgette": "zucchini",
    "red kidney beans": "kidney beans",
    "chickpeas, canned": "chickpeas",
}

ALLERGEN_ALIASES = {
    "milk": "dairy",
    "cheese": "dairy",
    "butter": "dairy",
    "wheat": "wheat",
    "gluten": "gluten",
    "peanut": "peanuts",
    "almond": "tree_nuts",
    "walnut": "tree_nuts",
    "cashew": "tree_nuts",
    "hazelnut": "tree_nuts",
    "soybean": "soy",
    "soya": "soy",
    "shrimp": "shellfish",
    "prawn": "shellfish",
}


def normalize(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9\s-]", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return ALIASES.get(value, value)


def parse_ingredient_text(value: str | list[str] | None) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        parts = value
    else:
        parts = re.split(r"[,\n;]", value)
    cleaned = []
    seen = set()
    for part in parts:
        item = normalize(str(part))
        if item and item not in seen:
            cleaned.append(item)
            seen.add(item)
    return cleaned


def _matches(pantry_item: str, recipe_item: str) -> bool:
    pantry_item = normalize(pantry_item)
    recipe_item = normalize(recipe_item)
    if pantry_item == recipe_item:
        return True
    # Accept common user inputs such as "fresh spinach" or "canned chickpeas".
    return pantry_item in recipe_item or recipe_item in pantry_item


def _allergen_blocked(recipe: dict[str, Any], avoided: set[str]) -> bool:
    recipe_allergens = set(recipe.get("allergens", []))
    expanded = set(avoided)
    if "dairy" in expanded:
        expanded.add("milk")
    if "gluten" in expanded:
        expanded.add("wheat")
    if "wheat" in expanded:
        expanded.add("gluten")
    return bool(recipe_allergens.intersection(expanded))


def recommend_recipes(
    ingredients: str | list[str],
    dietary_preferences: list[str] | None = None,
    avoid_ingredients: str | list[str] | None = None,
    allergens_to_avoid: list[str] | None = None,
    servings: int = 2,
    limit: int = 5,
) -> dict[str, Any]:
    pantry = parse_ingredient_text(ingredients)
    avoided_items = parse_ingredient_text(avoid_ingredients)
    diets = {str(item).lower().strip() for item in (dietary_preferences or []) if str(item).strip()}
    avoided_allergens = {str(item).lower().strip() for item in (allergens_to_avoid or []) if str(item).strip()}

    if not pantry:
        return {
            "results": [],
            "message": "Add at least one ingredient to find recipes from your pantry.",
            "pantry": [],
        }

    results: list[dict[str, Any]] = []
    for recipe in RECIPES:
        recipe_diets = set(recipe.get("diets", []))
        if not diets.issubset(recipe_diets):
            continue
        if _allergen_blocked(recipe, avoided_allergens):
            continue
        recipe_ingredients = recipe["ingredients"] + recipe.get("optional_ingredients", [])
        if any(_matches(avoid, recipe_item) for avoid in avoided_items for recipe_item in recipe_ingredients):
            continue

        matched = [item for item in recipe["ingredients"] if any(_matches(pantry_item, item) for pantry_item in pantry)]
        if not matched:
            continue
        missing = [item for item in recipe["ingredients"] if item not in matched]
        match_ratio = len(matched) / max(1, len(recipe["ingredients"]))
        results.append({
            **recipe,
            "matched_ingredients": matched,
            "missing_ingredients": missing,
            "match_percent": round(match_ratio * 100),
            "requested_servings": max(1, min(12, int(servings))),
        })

    results.sort(key=lambda item: (len(item["matched_ingredients"]), item["match_percent"], -item["prep_minutes"]), reverse=True)
    results = results[: max(1, min(10, int(limit)))]
    message = (
        f"Found {len(results)} recipe matches. Results are ranked by how many of your ingredients they use."
        if results
        else "No close matches yet. Add more ingredients or remove a filter. You can also add staples such as rice, beans, tomato, onion or spinach."
    )
    return {"results": results, "message": message, "pantry": pantry}
