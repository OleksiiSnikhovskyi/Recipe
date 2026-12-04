import importlib
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
compact = importlib.import_module('compact_print_library')


def test_only_long_recipes_use_smaller_prose_and_never_wrong_recipe():
    normal = {'id': 7, 'pages': 2, 'body_font_pt': 16}
    smaller = {'id': 7, 'pages': 1, 'body_font_pt': 14}
    assert compact.select_render(normal, smaller) is normal
    normal['pages'] = 3
    with pytest.raises(ValueError):
        compact.select_render(normal)
    assert compact.select_render(normal, smaller) is smaller
    with pytest.raises(ValueError):
        compact.select_render(normal, {**smaller, 'id': 8})
    assert compact.select_render(normal, {**smaller, 'pages': 4}) is normal


def test_export_paths_remain_usable_from_another_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(compact.review, 'load_photo_map', lambda _: {})
    monkeypatch.setattr(compact.review, 'load_youtube_map', lambda _: {})
    def prepare(row, review, root, output, photos, videos, **kwargs):
        path = output / 'sample.docx'
        path.write_bytes(b'document')
        return {'id': row['id'], 'docx': str(path), 'body_font_pt': kwargs['body_font_pt']}
    def convert(items):
        result = []
        for item in items:
            pdf = Path(item['docx']).with_suffix('.pdf')
            pdf.write_bytes(b'pdf')
            result.append({**item, 'pdf': str(pdf), 'status': 'RENDERED', 'pages': 1,
                           'docx_sha256': compact.review.digest(item['docx']),
                           'pdf_sha256': compact.review.digest(pdf)})
        return result
    monkeypatch.setattr(compact.review, 'render', prepare)
    monkeypatch.setattr(compact.review, 'convert_batch', convert)
    result = compact.build([{'id': 7, 'title': 'Рецепт'}], {}, tmp_path, Path('relative-export'))
    another = tmp_path / 'another'
    another.mkdir()
    monkeypatch.chdir(another)
    assert all(Path(result[0][kind]).is_absolute() and Path(result[0][kind]).is_file()
               for kind in ('docx', 'pdf'))
