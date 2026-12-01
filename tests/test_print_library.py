import importlib
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
review = importlib.import_module("review_print_library")
publish = importlib.import_module("publish_reviewed_prints")


def test_screening_does_not_claim_verified_quantities():
    result = review.audit({"id": 1, "title": "Пиріг", "created_at": "2026-01-01",
                           "recipe_text": "Тісто: 100 г цукру\nНачинка: 50 г цукру",
                           "ingredients": [{"name": "Цукор", "quantity": 100}],
                           "steps": [{"instruction": "Дописати вручну"}]})
    assert "check_sugar_components" in result["flags"]
    assert "incomplete_steps" in result["flags"]
    assert result["status"] == "SCREENED_NOT_VERIFIED"


class FakeDAV:
    def __init__(self, conflict=False, corrupt=False):
        self.files = {"docx": b"old docx", "pdf": b"old pdf"}
        self.puts = []
        self.conflict, self.corrupt = conflict, corrupt

    def get(self, url, **kwargs):
        kind = url.rsplit(".", 1)[-1]
        data = self.files[kind]
        if self.corrupt and self.puts:
            data = b"corrupt readback"
        return SimpleNamespace(status_code=200, content=data, headers={"ETag": '"baseline"'})

    def put(self, url, data, headers, **kwargs):
        assert headers["If-Match"] == '"baseline"'
        self.puts.append(url)
        if not self.conflict:
            self.files[url.rsplit(".", 1)[-1]] = data
        return SimpleNamespace(status_code=412 if self.conflict else 204)


def prepared_files(tmp_path):
    result = {}
    for kind in ("docx", "pdf"):
        path = tmp_path / ("new." + kind)
        path.write_bytes(("new " + kind).encode())
        result[kind] = str(path)
        result[kind + "_sha256"] = review.digest(path)
    return result


def test_remote_replacement_preserves_both_originals_before_write(tmp_path):
    session = FakeDAV()
    journal = io.StringIO()
    publish.replace_pair(session, {"id": 7, "title": "Пиріг", "category": "Випічка"},
                         prepared_files(tmp_path), tmp_path, journal)
    assert (tmp_path / "remote-originals/7/original.pdf").read_bytes() == b"old pdf"
    assert (tmp_path / "remote-originals/7/original.docx").read_bytes() == b"old docx"
    assert len(session.puts) == 2
    assert [json.loads(line)["status"] for line in journal.getvalue().splitlines()] == [
        "PREPARED", "FILE_VERIFIED", "FILE_VERIFIED"]


@pytest.mark.parametrize("options", [{"conflict": True}, {"corrupt": True}])
def test_remote_conflict_or_failed_readback_stops_without_second_write(tmp_path, options):
    session = FakeDAV(**options)
    with pytest.raises(RuntimeError):
        publish.replace_pair(session, {"id": 7, "title": "Пиріг", "category": "Випічка"},
                             prepared_files(tmp_path), tmp_path, io.StringIO())
    assert len(session.puts) == 1
