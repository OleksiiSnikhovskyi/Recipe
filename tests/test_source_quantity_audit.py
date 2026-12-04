import importlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
audit = importlib.import_module("source_quantity_audit")


def test_literal_quantities_ranges_and_offsets():
    text = "Цукор-150гр.; 0,5 кг; 1/4 ч.л.; 50-100 г; 1½ склянки; 1 1/2 cups"
    values = audit.source_amounts(text)
    assert [(x["quantity_exact"], x["range_exact"], x["unit"]) for x in values] == [
        ("150", None, "g"), ("1/2", None, "kg"), ("1/4", None, "tsp"),
        (None, ["50", "100"], "g"), ("3/2", None, "glass"), ("3/2", None, "cup")]
    assert all(text[x["start"]:x["end"]] == x["raw"] for x in values)


def test_unit_boundaries_do_not_turn_oven_values_or_spoons_into_litres():
    values = audit.source_amounts("180 градусів, 45 хвилин, 30x10 см, 2 ложки, 1 л")
    assert [(x["quantity"], x["unit"]) for x in values] == [(2, "spoon"), (1, "l")]


def test_preserve_repeated_equal_allocations():
    assert len(audit.source_amounts("50 г цукру\n50 г цукру")) == 2


def fixture(ingredients, text):
    return audit.audit_recipe(
        {"id": 1, "title": "Рецепт", "ingredients": ingredients, "steps": ["Змішати"]},
        {"source": text, "source_available": True, "source_sha256": "test", "source_kind": "test"})


def test_embedded_gram_amount_requires_same_named_source_line():
    result = fixture([{"name": "Сахар-150гр", "quantity": 1, "unit": "шт"}],
                     "Ингредиенты:\nСахар-150гр.\nПриготовление:\nЗмішати")
    assert result["proposals"][0]["amount"]["quantity"] == 150
    assert result["proposals"][0]["amount"]["unit"] == "g"
    assert result["proposals"][0]["status"] == "PENDING_PRIMARY_REVIEW"
    absent = fixture([{"name": "Сахар-150гр", "quantity": 1, "unit": "шт"}],
                     "Ингредиенты:\nВанильный сахар-150гр.")
    assert absent["proposals"] == []


def test_shared_number_does_not_verify_wrong_named_ingredient():
    result = fixture([{"name": "Борошно", "quantity": 150, "unit": "г"}],
                     "Ингредиенты:\nМиндальная мука-150гр.")
    assert result["items"][0]["status"] == "AMOUNT_LITERAL_EXISTS_NAME_NEEDS_REVIEW"
    assert result["status"] == "CHECKED_DIMENSIONS_ONLY_NOT_FULL_APPROVAL"


def test_exact_name_and_mass_scale_match_but_not_full_recipe_approval():
    result = fixture([{"name": "Борошно", "quantity": 1000, "unit": "г"}],
                     "Інгредієнти:\n1 кг борошна\nПриготування:\n180 градусів")
    assert result["items"][0]["status"] == "EXACT_NAME_AND_AMOUNT_LINE"
    assert result["source_amount_line_count"] == 1


def test_range_note_remains_a_range_not_midpoint():
    result = fixture([{"name": "Цукор", "quantity": None, "unit": "г",
                       "notes": "кількість у джерелі: 50-100"}],
                     "Інгредієнти:\nЦукор-50-100 г")
    assert result["items"][0]["status"] == "EXACT_NAME_AND_AMOUNT_LINE"


def test_missing_source_is_explicit():
    result = audit.audit_recipe({"id": 1, "title": "Рецепт", "ingredients": [], "steps": []},
                                 {"source": "", "source_available": False,
                                  "source_sha256": "test", "source_kind": "test"})
    assert "SOURCE_UNAVAILABLE" in result["flags"]
    assert "METHOD_INCOMPLETE" in result["flags"]
