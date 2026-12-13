from app.recipes import recommend_recipes


def test_vegan_match_respects_selected_diet_and_dairy_exclusion():
    result = recommend_recipes(
        ingredients=["chickpeas", "spinach", "tomato", "onion", "garlic"],
        dietary_preferences=["vegan", "dairy_free"],
        allergens_to_avoid=["dairy"],
    )
    assert result["results"]
    titles = [recipe["title"] for recipe in result["results"]]
    assert "Chickpea and Spinach Curry" in titles
    assert all("vegan" in recipe["diets"] for recipe in result["results"])
    assert all("dairy" not in recipe["allergens"] for recipe in result["results"])


def test_fish_allergen_exclusion_removes_tuna_recipe():
    result = recommend_recipes(
        ingredients=["tuna", "white beans", "celery", "lemon"],
        allergens_to_avoid=["fish"],
    )
    assert all(recipe["id"] != "tuna-white-bean-salad" for recipe in result["results"])


def test_avoid_ingredient_removes_recipe():
    result = recommend_recipes(
        ingredients=["eggs", "spinach", "mushrooms", "onion"],
        avoid_ingredients=["mushrooms"],
    )
    assert all(recipe["id"] != "spinach-mushroom-omelette" for recipe in result["results"])


def test_empty_pantry_returns_helpful_message():
    result = recommend_recipes(ingredients=[])
    assert result["results"] == []
    assert "at least one ingredient" in result["message"].lower()
