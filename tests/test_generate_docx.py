import importlib.util
from pathlib import Path
from io import BytesIO

from docx import Document


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "generate_docx.py"
SPEC = importlib.util.spec_from_file_location("generate_docx", MODULE_PATH)
generate_docx = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(generate_docx)


def sample_recipe():
    return {
        "title": "Борщ український",
        "category": "Перші страви",
        "description": "Насичений домашній борщ.",
        "servings": 6,
        "prep_time_minutes": 20,
        "cook_time_minutes": 90,
        "ingredients": [
            {"name": "Буряк", "quantity": 2, "unit": "шт", "notes": "середній"},
            {"name": "Капуста", "quantity": 300, "unit": "г"},
        ],
        "steps": [
            {"step_number": 1, "instruction": "Підготуйте овочі.", "duration_minutes": 15},
            {"step_number": 2, "instruction": "Зваріть бульйон."},
        ],
        "nutrition": {
            "per_serving": {"calories": 180, "protein": 6, "fat": 8, "carbohydrates": 20}
        },
        "source": {
            "video_id": "abc123",
            "video_url": "https://www.youtube.com/watch?v=abc123",
            "youtube_channel": "Кухня",
        },
        "transcription": {
            "source": "youtube_auto_captions",
            "language": "uk",
            "warning": "",
        },
    }


def test_generate_docx_returns_readable_word_document():
    docx_bytes = generate_docx.generate_docx(sample_recipe())

    assert docx_bytes.startswith(b"PK")

    output = Path("tmp_test_recipe.docx")
    try:
        output.write_bytes(docx_bytes)
        document = Document(output)
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)

        assert "Борщ український" in text
        assert "Інгредієнти" in text
        assert "Приготування" in text
        assert "Транскрипція" not in text
        assert "youtube_auto_captions" not in text
    finally:
        if output.exists():
            output.unlink()


def test_recipe_from_db_row_merges_structured_columns():
    row = {
        "id": 7,
        "video_id": "abc123",
        "title": "Борщ",
        "category": "Перші страви",
        "description": "Опис",
        "recipe_text": "{}",
        "ingredients": '[{"name":"Вода","quantity":1,"unit":"л"}]',
        "steps": '[{"step_number":1,"instruction":"Закипʼятити воду"}]',
        "nutrition": '{"per_serving":{"calories":50}}',
        "youtube_url": "https://youtu.be/abc123",
        "youtube_channel": "Канал",
        "thumbnail_url": "",
        "transcript_source": "youtube_captions",
        "transcript_language": "uk",
        "transcription_warning": "",
    }

    recipe = generate_docx.recipe_from_db_row(row)

    assert recipe["id"] == 7
    assert recipe["ingredients"][0]["name"] == "Вода"
    assert recipe["steps"][0]["instruction"] == "Закипʼятити воду"
    assert recipe["source"]["video_id"] == "abc123"


def test_ingredients_have_one_heading_per_component_and_keep_both_sugars():
    recipe = sample_recipe()
    recipe["ingredients"] = [
        {"name": "Цукор", "quantity": 100, "unit": "г", "component": "Тісто"},
        {"name": "Борошно", "quantity": 200, "unit": "г", "component": "Тісто"},
        {"name": "Цукор", "quantity": 50, "unit": "г", "component": "Начинка"},
    ]
    document = Document(BytesIO(generate_docx.generate_docx(recipe)))
    rows = document.tables[0].rows
    assert [row.cells[0].text for row in rows] == [
        "Інгредієнт", "Тісто", "Цукор", "Борошно", "Начинка", "Цукор"]
    assert rows[2].cells[1].text == "100 г"
    assert rows[5].cells[1].text == "50 г"
    assert document.styles["Normal"].font.size.pt == 16


def test_source_quantity_range_prints_in_amount_column_without_guessing():
    recipe = sample_recipe()
    recipe["ingredients"] = [
        {"name": "Цукор", "quantity": None, "unit": "г", "notes": "кількість у джерелі: 50-100"},
        {"name": "Олія", "quantity": None, "unit": "", "notes": "за смаком"},
        {"name": "Сіль", "quantity": 0, "unit": "г", "notes": ""},
    ]
    document = Document(BytesIO(generate_docx.generate_docx(recipe)))
    rows = document.tables[0].rows
    assert rows[1].cells[1].text == "50-100 г"
    assert rows[1].cells[0].text == "Цукор"
    assert rows[2].cells[0].text == "Олія\nза смаком"
    assert rows[2].cells[1].text == "не вказано"
    assert rows[3].cells[1].text == "0 г"
    assert recipe["ingredients"][0]["quantity"] is None


def test_ranges_keep_preparation_notes_and_thirds_stay_readable():
    recipe = sample_recipe()
    recipe["ingredients"] = [
        {"name": "Борошно", "quantity": None, "unit": "г",
         "notes": "кількість у джерелі: 5-10; Для розкачування"},
        {"name": "Сіль", "quantity": 1 / 3, "unit": "ч. л."},
    ]
    rows = Document(BytesIO(generate_docx.generate_docx(recipe))).tables[0].rows
    assert rows[1].cells[0].text == "Борошно\nДля розкачування"
    assert rows[1].cells[1].text == "5-10 г"
    assert rows[2].cells[1].text == "1/3 ч. л."
