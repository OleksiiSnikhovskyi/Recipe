import importlib.util
from pathlib import Path
from io import BytesIO

from docx import Document


MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "generate_docx.py"
SPEC = importlib.util.spec_from_file_location("generate_docx", MODULE_PATH)
generate_docx = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(generate_docx)


def ingredient_table(document):
    return next(table for table in document.tables if table.cell(0, 0).text == "Інгредієнт")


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
    rows = ingredient_table(document).rows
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
    rows = ingredient_table(document).rows
    assert rows[1].cells[1].text == "50-100 г"
    assert rows[1].cells[0].text == "Цукор"
    assert rows[2].cells[0].text == "Олія (за смаком)"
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
    rows = ingredient_table(Document(BytesIO(generate_docx.generate_docx(recipe)))).rows
    assert rows[1].cells[0].text == "Борошно (Для розкачування)"
    assert rows[1].cells[1].text == "5-10 г"
    assert rows[2].cells[1].text == "1/3 ч. л."


def test_compact_prose_preserves_16pt_ingredients_and_top_qr():
    recipe = sample_recipe()
    recipe['transcription']['warning'] = 'captions: missing module'
    doc = Document(BytesIO(generate_docx.generate_docx(recipe, body_font_pt=14)))
    assert doc.styles['Normal'].font.size.pt == 14
    assert doc.paragraphs[0].runs[0].font.size.pt == 18
    table = ingredient_table(doc)
    assert all(run.font.size.pt == 16 for row in table.rows for cell in row.cells
               for paragraph in cell.paragraphs for run in paragraph.runs)
    assert 'QR-код відео' in doc.tables[0].cell(0, 1).text
    assert 'Джерело' not in [p.text for p in doc.paragraphs]
    assert 'Згенеровано:' in doc.sections[0].footer.paragraphs[0].text
    assert not any('Згенеровано:' in p.text or 'captions:' in p.text for p in doc.paragraphs)


def test_compact_description_keeps_essential_notes_and_print_overrides_are_separate():
    assert generate_docx.compact_description('Ніжний та смачний пиріг.') == ''
    assert generate_docx.compact_description('Форма 24 см. Оберіть один варіант.')
    assert generate_docx.compact_description('Безглютеновий варіант. Залиште на ніч.')
    assert generate_docx.compact_description('Додайте половину склянки води.')
    recipe = sample_recipe()
    recipe['_print_title'] = 'Борщ'
    recipe['_print_description'] = 'Важлива примітка'
    recipe['servings'] = None
    recipe['prep_time_minutes'] = None
    recipe['cook_time_minutes'] = None
    doc = Document(BytesIO(generate_docx.generate_docx(recipe)))
    assert doc.paragraphs[0].text == 'Борщ'
    assert 'Важлива примітка' in [p.text for p in doc.paragraphs]
    assert 'не вказано' not in doc.tables[0].cell(0, 0).text
    assert recipe['title'] == 'Борщ український'


def test_ingredient_row_pagination_flags_are_idempotent():
    from docx.oxml.ns import qn
    row = Document().add_table(rows=1, cols=1).rows[0]
    for _ in range(2):
        generate_docx._forbid_row_split(row)
        generate_docx._repeat_header(row)
    properties = row._tr.get_or_add_trPr()
    assert len(properties.findall(qn('w:cantSplit'))) == 1
    assert len(properties.findall(qn('w:tblHeader'))) == 1


def test_only_known_technical_placeholder_is_compacted_without_source_mutation():
    import copy
    steps = [{"instruction": "Кроки, запропоновані LLM, містили інгредієнти, яких немає у джерелі, і були відхилені. Спосіб приготування потрібно дописати вручну з джерела. Інгредієнти: Цукор, Борошно."},
             {"instruction": "Випікайте при 180 °C 45 хвилин.", "notes": "Не відкривайте духовку."}]
    original = copy.deepcopy(steps)
    compacted = generate_docx.compact_steps(steps)
    assert steps == original
    assert compacted[0]['instruction'] == 'Спосіб приготування потребує звірки з оригіналом.'
    assert compacted[1] == steps[1]


def test_ingredient_notes_flow_inline_without_forced_line_breaks():
    recipe = sample_recipe()
    recipe['ingredients'] = [
        {'name': 'Маскарпоне', 'quantity': 150, 'unit': 'г', 'notes': 'холодний'},
        {'name': 'Холодні\nвершки', 'quantity': 150, 'unit': 'мл',
         'notes': 'жирністю не менше\n30%'},
    ]
    table = ingredient_table(Document(BytesIO(generate_docx.generate_docx(recipe))))
    assert table.rows[1].cells[0].text == 'Маскарпоне (холодний)'
    assert table.rows[2].cells[0].text == 'Холодні вершки (жирністю не менше 30%)'
    assert not table._tbl.xpath('.//w:br')
    assert all(run.font.size.pt == 16 for row in table.rows for cell in row.cells
               for paragraph in cell.paragraphs for run in paragraph.runs if run.text)
