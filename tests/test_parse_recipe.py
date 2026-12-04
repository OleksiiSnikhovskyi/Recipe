import importlib.util
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "parse_recipe.py"
SPEC = importlib.util.spec_from_file_location("parse_recipe", MODULE_PATH)
parse_recipe = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(parse_recipe)


def test_build_source_text_includes_all_available_sources():
    result = parse_recipe.build_source_text(
        "Pasta",
        "Ingredient list",
        {"text": "Boil for ten minutes", "language": "en"},
    )

    assert "VIDEO TITLE:\nPasta" in result
    assert "VIDEO DESCRIPTION:\nIngredient list" in result
    assert "VIDEO TRANSCRIPT (language: en):\nBoil for ten minutes" in result


def test_build_source_text_truncates_large_context(monkeypatch):
    monkeypatch.setattr(parse_recipe, "MAX_SOURCE_TEXT_CHARS", 40)

    result = parse_recipe.build_source_text(
        "Long recipe",
        "x" * 100,
        {"text": "y" * 100, "language": "en"},
    )

    assert len(result) > 40
    assert "[TRUNCATED:" in result


def test_transcription_prefers_youtube_captions(monkeypatch):
    expected = {
        "text": "caption text",
        "language": "uk",
        "source": "youtube_captions",
        "warning": "",
    }
    monkeypatch.setattr(parse_recipe, "fetch_youtube_captions", lambda _video_id: expected)
    monkeypatch.setattr(
        parse_recipe,
        "transcribe_youtube_audio",
        lambda _video_id: pytest.fail("Whisper fallback must not run"),
    )

    assert parse_recipe.get_video_transcription("video123") == expected


def test_transcription_falls_back_to_whisper(monkeypatch):
    monkeypatch.setattr(
        parse_recipe,
        "fetch_youtube_captions",
        lambda _video_id: (_ for _ in ()).throw(RuntimeError("no captions")),
    )
    expected = {
        "text": "audio transcript",
        "language": "pl",
        "source": "whisper_audio",
        "warning": "",
    }
    monkeypatch.setattr(parse_recipe, "transcribe_youtube_audio", lambda _video_id: expected)

    assert parse_recipe.get_video_transcription("video123") == expected


def test_transcription_degrades_to_description_only(monkeypatch):
    monkeypatch.setattr(
        parse_recipe,
        "fetch_youtube_captions",
        lambda _video_id: (_ for _ in ()).throw(RuntimeError("no captions")),
    )
    monkeypatch.setattr(
        parse_recipe,
        "transcribe_youtube_audio",
        lambda _video_id: (_ for _ in ()).throw(RuntimeError("download failed")),
    )

    result = parse_recipe.get_video_transcription("video123")

    assert result["source"] == "description_only"
    assert result["text"] == ""
    assert "no captions" in result["warning"]
    assert "download failed" in result["warning"]


def test_extract_recipe_enriches_result_with_transcription(monkeypatch):
    monkeypatch.setattr(
        parse_recipe,
        "extract_recipe_ollama",
        lambda _source_text, metadata: parse_recipe.normalize_recipe(
            {
                "title": "Борщ",
                "category": "Перші страви",
                "description": "Короткий опис борщу",
                "ingredients": [{"name": "Буряк", "quantity": "2", "unit": "шт"}],
                "steps": ["Додати буряк"],
            },
            metadata,
            None,
            "ollama:test",
        ),
    )
    monkeypatch.setattr(parse_recipe, "LLM_PROVIDER", "ollama")
    transcription = {
        "text": "Add beetroot",
        "language": "en",
        "source": "youtube_captions",
        "warning": "",
    }

    result = parse_recipe.extract_recipe(
        "Vegetable soup",
        {"title": "Borscht", "video_id": "video123"},
        transcription,
    )

    assert result["description"] == "Короткий опис борщу"
    assert result["schema_version"] == "1.1"
    assert result["category"] == "Перші страви"
    assert result["ingredients"][0]["quantity"] == 2.0
    assert result["transcription"] == transcription


def test_normalize_recipe_applies_schema_defaults():
    result = parse_recipe.normalize_recipe(
        {
            "title": "Cake",
            "category": "unknown",
            "prep_time_minutes": "10",
            "cook_time_minutes": "20",
            "ingredients": ["Sugar"],
            "steps": [{"instruction": "Mix"}],
            "nutrition": {},
        },
        {"video_id": "abc123", "video_url": "https://youtu.be/abc123"},
        {"source": "description_only", "language": "", "warning": "", "text": ""},
        "ollama:test",
    )

    assert result["schema_version"] == "1.1"
    assert result["category"] == "Інше"
    assert result["total_time_minutes"] == 30.0
    assert result["ingredients"][0] == {"name": "Sugar", "quantity": None, "unit": "", "notes": ""}
    assert result["steps"][0]["step_number"] == 1
    assert result["metadata"]["extraction_method"] == "ollama:test"


def test_category_aliases_are_normalized():
    assert parse_recipe._normalize_category("Main Course") == "Другі страви"
    assert parse_recipe._normalize_category("dessert") == "Десерти"


def test_extract_explicit_ingredients_from_description():
    description = (
        "Рецепт :Млинці : 4 яйця ; 500 мл молока ; 30 гр олії ; "
        "0,5 ч л солі ; ст л цукру ; 0,5 ст л крохмаль ; 180 гр борошно . "
        "Курка до 2 кг ; цибуля ; печериці 200 гр ; майонез 1-2 ст л ; "
        "часник 4 зуб ; морква по корейські 200 гр ; яйце ; 100 мл молоко ."
    )

    result = parse_recipe.extract_explicit_ingredients_from_description(description)

    by_name = {item["name"].lower(): item for item in result}
    assert by_name["яйця"]["quantity"] == 4
    assert by_name["яйця"]["unit"] == "шт"
    assert by_name["молока"]["quantity"] == 500
    assert by_name["молока"]["unit"] == "мл"
    assert by_name["олії"]["quantity"] == 30
    assert by_name["олії"]["unit"] == "г"
    assert by_name["солі"]["quantity"] == 0.5
    assert by_name["солі"]["unit"] == "ч. л."
    assert by_name["цукру"]["quantity"] is None
    assert by_name["цукру"]["unit"] == "ст. л."
    assert by_name["борошно"]["quantity"] == 180
    assert by_name["борошно"]["unit"] == "г"
    assert by_name["курка"]["unit"] == "кг"
    assert "до 2" in by_name["курка"]["notes"]
    assert by_name["печериці"]["quantity"] == 200
    assert by_name["морква по корейські"]["quantity"] == 200


def test_extract_recipe_prefers_explicit_description_ingredients(monkeypatch):
    monkeypatch.setattr(
        parse_recipe,
        "extract_recipe_ollama",
        lambda _source_text, metadata: parse_recipe.normalize_recipe(
            {
                "title": "Курка з млинцями",
                "category": "Main Course",
                "description": "Фарширована курка з млинцями.",
                "ingredients": [{"name": "лимонний сік", "quantity": 1, "unit": "мл"}],
                "steps": ["Підготувати курку"],
            },
            metadata,
            None,
            "ollama:test",
        ),
    )
    monkeypatch.setattr(parse_recipe, "LLM_PROVIDER", "ollama")

    result = parse_recipe.extract_recipe(
        "Рецепт: Млинці: 4 яйця; 500 мл молока; Курка до 2 кг; печериці 200 гр.",
        {"title": "Курка з млинцями", "video_id": "2XlxQoXUJGE"},
        {"source": "description_only", "language": "", "warning": "", "text": ""},
    )

    names = {item["name"].lower() for item in result["ingredients"]}
    assert "лимонний сік" not in names
    assert {"яйця", "молока", "курка", "печериці"}.issubset(names)
    assert result["category"] == "Другі страви"
    assert result["description"] == "Фарширована курка з млинцями."


def test_extract_recipe_replaces_hallucinated_steps(monkeypatch):
    monkeypatch.setattr(
        parse_recipe,
        "extract_recipe_ollama",
        lambda _source_text, metadata: parse_recipe.normalize_recipe(
            {
                "title": "Курочка в печі з млинцями",
                "category": "Другі страви",
                "description": "Піца з куркою, млинцями, сиром та корейською морквою",
                "ingredients": [{"name": "сир", "quantity": 100, "unit": "г"}],
                "steps": [
                    "Приготуйте млинці з молока, яєць, піску, солі, зелені та кислоти.",
                    "Додайте сир та корейську моркву.",
                ],
            },
            metadata,
            None,
            "ollama:test",
        ),
    )
    monkeypatch.setattr(parse_recipe, "LLM_PROVIDER", "ollama")

    result = parse_recipe.extract_recipe(
        "Рецепт: Млинці: 4 яйця; 500 мл молока; 180 гр борошно. Курка до 2 кг; печериці 200 гр; морква по корейські 200 гр.",
        {"title": "Курка з млинцями", "video_id": "2XlxQoXUJGE"},
        {"source": "description_only", "language": "", "warning": "", "text": ""},
    )

    instructions = " ".join(step["instruction"].lower() for step in result["steps"])
    assert result["title"] == "Курка з млинцями"
    assert "сир" not in instructions
    assert "піс" not in instructions
    assert "кислот" not in instructions
    assert "безпечну реконструкцію" in " ".join(result["warnings"])


def test_translated_title_is_not_overwritten_by_original_korean_title(monkeypatch):
    monkeypatch.setattr(parse_recipe, "LLM_PROVIDER", "ollama")
    monkeypatch.setattr(parse_recipe, "extract_recipe_ollama", lambda *_: {
        "title": "Шоколадний торт", "ingredients": [], "steps": []})
    result = parse_recipe.extract_recipe(
        "Chocolate cake", {"title": "초콜릿 케이크 | Chocolate cake"},
        {"source": "description_only", "text": ""})
    assert result["title"] == "Шоколадний торт"
    assert result["source"]["original_title"] == "초콜릿 케이크 | Chocolate cake"


def test_separate_sugar_portions_survive_normalization():
    portions = [
        {"name": "цукор", "quantity": 100, "unit": "г", "notes": "тісто"},
        {"name": "цукор", "quantity": 50, "unit": "г", "notes": "начинка"},
        {"name": "цукор", "quantity": 50, "unit": "г", "notes": "друга начинка"},
    ]
    assert parse_recipe._dedupe_ingredients(portions) == portions
    same = [{"name": "цукор", "quantity": 50, "unit": "г", "notes": ""}] * 2
    assert parse_recipe._dedupe_ingredients(same) == same
    explicit = parse_recipe.extract_explicit_ingredients_from_description(
        "Рецепт: 50 г цукор; 50 г цукор; 100 г цукор; 200 г борошно"
    )
    assert [item["quantity"] for item in explicit[:3]] == [50, 50, 100]


def test_explicit_ingredients_preserve_separate_egg_amounts():
    description = "Рецепт: Млинці: 4 яйця; 500 мл молока; яйце; 180 гр борошно."

    result = parse_recipe.extract_explicit_ingredients_from_description(description)
    deduped = parse_recipe._dedupe_ingredients(parse_recipe._normalize_ingredients(result))

    eggs = [item for item in deduped if item["name"].lower() in {"яйце", "яйця"}]
    assert eggs == [
        {"name": "яйця", "quantity": 4.0, "unit": "шт", "notes": ""},
        {"name": "яйце", "quantity": None, "unit": "", "notes": ""},
    ]


def test_explicit_ingredients_do_not_invent_one_piece_for_unknown_amount():
    description = "Рецепт: цибуля; яйце; пара морквин; печериці 200 гр."

    result = parse_recipe.extract_explicit_ingredients_from_description(description)
    by_name = {item["name"].lower(): item for item in result}

    assert by_name["цибуля"]["quantity"] is None
    assert by_name["цибуля"]["unit"] == ""
    assert by_name["яйце"]["quantity"] is None
    assert by_name["яйце"]["unit"] == ""
    assert by_name["морквин"]["quantity"] == 2
    assert by_name["морквин"]["unit"] == "шт"
    assert by_name["печериці"]["quantity"] == 200
    assert by_name["печериці"]["unit"] == "г"


def test_multiline_dashed_quantities_keep_grams_and_exclude_baking_text():
    result = parse_recipe.extract_explicit_ingredients_from_description(
        "Інгредієнти:\nЯєчний білок -104 гр.\nЦукор-150гр.\nБорошно-145 гр.\n"
        "Какао-порошок -18 гр.\nЦукрова пудра -94 гр.\nВипікайте при 180 градусах 25 хвилин."
    )
    assert [(x["quantity"], x["unit"]) for x in result] == [
        (104, "г"), (150, "г"), (145, "г"), (18, "г"), (94, "г")]


def test_dashed_source_range_is_not_a_single_piece():
    item = parse_recipe._parse_ingredient_fragment("Цукор-50-100 гр.")
    assert item["name"] == "Цукор"
    assert item["quantity"] is None
    assert item["unit"] == "г"
    assert item["notes"] == "кількість у джерелі: 50-100"


def test_spoon_without_number_does_not_invent_a_quantity():
    item = parse_recipe._parse_ingredient_fragment("ст л цукру")
    assert item["quantity"] is None
    assert item["unit"] == "ст. л."


def test_foreign_raw_fragments_do_not_replace_translated_ingredients():
    translated = [{"name": "Цукор", "quantity": 150, "unit": "г", "notes": ""}]
    raw = [{"name": name, "quantity": 1, "unit": "шт", "notes": ""}
           for name in ("Сахар", "Миндальная мука", "Яичный белок", "Какао")]
    assert parse_recipe._prefer_explicit_ingredients(translated, raw) == translated


def test_component_preservation_does_not_drop_extra_explicit_ingredients():
    grouped = [
        {"name": name, "quantity": 100, "unit": "г", "notes": "", "component": "Тісто"}
        for name in ("Цукор", "Борошно", "Сіль", "Молоко")
    ]
    flat = [{k: v for k, v in item.items() if k != "component"} for item in grouped]
    assert parse_recipe._prefer_explicit_ingredients(grouped, flat) == grouped
    extra = flat + [{"name": "Масло", "quantity": 50, "unit": "г", "notes": ""}]
    assert parse_recipe._prefer_explicit_ingredients(grouped, extra) == extra
