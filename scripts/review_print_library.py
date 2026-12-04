#!/usr/bin/env python3
"""Offline audit and staged readable PDFs. Never modifies DB/Nextcloud.

Input is a private, read-only DB snapshot sorted newest first. Reviews are
explicit source-checked patches, never raw model output. Every render has its
own ID directory so equal recipe titles cannot overwrite each other's files.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

import generate_docx
import pdf_converter
from regenerate_all_documents import load_photo_map, load_youtube_map


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(row):
    ingredients, steps = row.get("ingredients"), row.get("steps")
    flags = []
    if not isinstance(ingredients, list) or not ingredients:
        flags.append("missing_ingredients")
        ingredients = []
    if any(not isinstance(x, dict) or not x.get("name") for x in ingredients):
        flags.append("unstructured_ingredients")
    if any(isinstance(x, dict) and x.get("quantity") is None for x in ingredients):
        flags.append("unknown_quantities")
    text = json.dumps([row.get("title"), ingredients, steps], ensure_ascii=False)
    if re.search(r"[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]", text):
        flags.append("untranslated_east_asian_text")
    if not isinstance(steps, list) or not steps:
        flags.append("missing_steps")
    if re.search(r"дописати вручну|були відхилені|не вдалося|не вказан|потрібно уточнити", str(steps), re.I):
        flags.append("incomplete_steps")
    source = row.get("recipe_text") or ""
    try:
        structured = json.loads(source)
        source = row.get("transcript") or ""
        if not source:
            flags.append("original_source_not_archived")
    except (ValueError, TypeError):
        structured = None
    sugar_rows = [x for x in ingredients if isinstance(x, dict) and re.search(r"цук|сахар|sugar", x.get("name", ""), re.I)]
    source_sugar_lines = [line.strip() for line in source.splitlines()
                          if re.search(r"цук|сахар|sugar", line, re.I) and re.search(r"\d", line)]
    # A screening signal only: source often repeats an ingredient in instructions.
    if len(source_sugar_lines) > len(sugar_rows):
        flags.append("check_sugar_components")
    if len(re.findall(r"цук|сахар|sugar", str(steps), re.I)) > len(sugar_rows):
        flags.append("check_sugar_in_steps")
    return {"id": row["id"], "title": row["title"], "created_at": row["created_at"],
            "ingredient_count": len(ingredients), "flags": flags,
            "source_sugar_lines": source_sugar_lines,
            "status": "SCREENED_NOT_VERIFIED"}


def local_path(value, root):
    path = Path(value)
    return path if path.is_absolute() else root / path


def backup(rows, root, output):
    target = output / "original-documents.tar.gz"
    if target.exists():
        return
    paths = {local_path(row[key], root).resolve()
             for row in rows for key in ("docx_path", "pdf_path") if row.get(key)}
    manifest = []
    for path in sorted(paths):
        path.relative_to(root.resolve())  # fail closed on unexpected external paths
        manifest.append({"path": str(path), "sha256": digest(path)})
    temp = target.with_suffix(".partial")
    with tarfile.open(temp, "w:gz") as archive:
        for item in manifest:
            archive.add(item["path"], arcname=str(Path(item["path"]).relative_to(root.resolve())))
    with tarfile.open(temp, "r:gz") as archive:
        for item in manifest:
            name = str(Path(item["path"]).relative_to(root.resolve()))
            if hashlib.sha256(archive.extractfile(name).read()).hexdigest() != item["sha256"]:
                raise RuntimeError("Backup verification failed")
    temp.replace(target)
    (output / "original-documents-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))


def render(row, review, root, output, photo_map, youtube_map, convert=True,
           body_font_pt=16, print_overrides=None):
    recipe = generate_docx.recipe_from_db_row(row)
    serious = {"missing_ingredients", "unstructured_ingredients", "untranslated_east_asian_text",
               "missing_steps", "incomplete_steps"}
    partial_review = bool(review and str(review.get("scope", "")).startswith("TARGETED_"))
    if (not review or partial_review) and serious.intersection(audit(row)["flags"]):
        recipe["review_warning"] = "Неповний рецепт: перед приготуванням звірте склад і кроки з оригіналом."
    if review:
        if not review.get("source_sha256") or not review.get("evidence"):
            raise ValueError("Review requires source hash and evidence")
        for key in ("ingredients", "steps", "description", "title"):
            if key in review:
                recipe[key] = review[key]
        for key in ("servings", "cook_time_minutes", "prep_time_minutes", "total_time_minutes"):
            if key in review:
                recipe[key] = review[key]
    for key in ("title", "description"):
        if print_overrides and key in print_overrides:
            recipe["_print_" + key] = print_overrides[key]
    recipe["source"]["thumbnail_url"] = recipe["source"].get("thumbnail_url") or photo_map.get(row["id"], "")
    recipe["source"]["video_url"] = youtube_map.get(row["id"]) or recipe["source"].get("video_url", "")
    if not str(recipe["source"]["video_url"]).startswith(("https://www.youtube.com/", "https://youtu.be/")):
        recipe["source"]["video_url"] = ""
    image = recipe["source"]["thumbnail_url"]
    if image and not image.startswith(("https://", "http://")):
        recipe["source"]["thumbnail_url"] = str(local_path(image, root))
    # Cache existing embedded photo to avoid 935 network reads and preserve source.
    if image.startswith(("http://", "https://")) and row.get("docx_path"):
        from docx import Document
        old = Document(local_path(row["docx_path"], root))
        if len(old.inline_shapes) > 1 or (old.inline_shapes and not recipe["source"]["video_url"]):
            shape = old.inline_shapes[0]
            embed = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
            part = old.part.related_parts[embed]
            cached = output / "photos" / f"{row['id']}{Path(part.partname).suffix}"
            cached.parent.mkdir(exist_ok=True)
            cached.write_bytes(part.blob)
            recipe["source"]["thumbnail_url"] = str(cached)
    folder = output / "rendered" / str(row["id"])
    generated = (generate_docx.write_docx(recipe, folder) if body_font_pt == 16 else
                 generate_docx.write_docx(recipe, folder, body_font_pt=body_font_pt))
    if not convert:
        return {"id": row["id"], "reviewed": bool(review), "docx": generated["docx_path"],
                "body_font_pt": body_font_pt}
    pdf = pdf_converter.convert_docx_to_pdf(generated["docx_path"])
    return validate_pdf({"id": row["id"], "reviewed": bool(review), "docx": generated["docx_path"]}, pdf)


def validate_pdf(prepared, pdf):
    import pdfplumber
    with pdfplumber.open(pdf) as document:
        text = "\n".join(page.extract_text() or "" for page in document.pages)
        sizes = [char["size"] for page in document.pages for char in page.chars if char["text"].isalpha()]
        if not text.strip() or not sizes or min(sizes) < 13.8:
            raise RuntimeError("PDF text/font validation failed")
        pages = len(document.pages)
    return {**prepared, "status": "RENDERED", "pdf": str(pdf),
            "docx_sha256": digest(prepared["docx"]), "pdf_sha256": digest(pdf),
            "pages": pages, "min_font_pt": round(min(sizes), 2)}


def convert_batch(prepared):
    """One LibreOffice startup per bounded batch; each input has a unique ID."""
    with tempfile.TemporaryDirectory(prefix="recipe-print-batch-") as temp:
        temp = Path(temp)
        inputs = []
        for item in prepared:
            target = temp / f"{item['id']}.docx"
            shutil.copyfile(item["docx"], target)
            inputs.append(str(target))
        profile = temp / "profile"
        result = subprocess.run([pdf_converter.LIBREOFFICE_PATH, "--headless", "--nologo",
                                 "--nofirststartwizard", f"-env:UserInstallation={profile.as_uri()}",
                                 "--convert-to", "pdf", "--outdir", str(temp), *inputs],
                                capture_output=True, timeout=max(120, len(inputs) * 30))
        if result.returncode:
            raise RuntimeError("Batch LibreOffice conversion failed")
        results = []
        for item in prepared:
            converted = temp / f"{item['id']}.pdf"
            target = Path(item["docx"]).with_suffix(".pdf")
            if not converted.exists():
                results.append({"id": item["id"], "status": "ERROR", "error_type": "MissingBatchPDF"})
                continue
            shutil.move(converted, target)
            try:
                results.append(validate_pdf(item, target))
            except Exception as exc:
                results.append({"id": item["id"], "status": "ERROR", "error_type": type(exc).__name__})
        return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reviews", type=Path)
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=25)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True, mode=0o700)
    rows = json.loads(args.snapshot.read_text())
    rows.sort(key=lambda row: (row.get("created_at") or "", row["id"]), reverse=True)
    reviews = json.loads(args.reviews.read_text()) if args.reviews else {}
    template_hash = digest(generate_docx.__file__) + digest(__file__) + digest(pdf_converter.__file__)
    report = [audit(row) for row in rows]
    (output / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    summary = {"total": len(rows), "flags": dict(Counter(flag for entry in report for flag in entry["flags"])),
               "reviewed_ids": list(reviews), "local_model": "BLOCKED_RESOURCE: Miledy unreachable; no inference performed"}
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    if not args.render:
        return
    backup(rows, root, output)
    photos = load_photo_map(root / "logs/onedrive_photo_backfill.jsonl")
    youtube = load_youtube_map(root / "logs/youtube_match.jsonl")
    log = output / "render-manifest.jsonl"
    completed = {}
    if log.exists():
        for line in log.read_text().splitlines():
            item = json.loads(line)
            if item.get("status") == "RENDERED":
                completed[item["id"]] = item
    with log.open("a") as handle:
        batch = []
        def flush_batch():
            if not batch:
                return
            for item in convert_batch(batch):
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
                handle.flush()
                print(json.dumps({k: item[k] for k in ("id", "status")}), flush=True)
            batch.clear()
        for row in rows[:args.limit or None]:
            input_hash = hashlib.sha256((template_hash + json.dumps([row, reviews.get(str(row["id"]))],
                                              ensure_ascii=False, sort_keys=True)).encode()).hexdigest()
            previous = completed.get(row["id"])
            if (previous and previous.get("input_sha256") == input_hash
                    and digest(previous["pdf"]) == previous["pdf_sha256"]
                    and digest(previous["docx"]) == previous["docx_sha256"]):
                continue
            try:
                result = render(row, reviews.get(str(row["id"])), root, output, photos, youtube, convert=False)
                result["input_sha256"] = input_hash
                batch.append(result)
                if len(batch) >= max(1, args.batch_size):
                    flush_batch()
                continue
            except Exception as exc:
                result = {"id": row["id"], "status": "ERROR", "error_type": type(exc).__name__}
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
            handle.flush()
            print(json.dumps({k: result[k] for k in ("id", "status")}), flush=True)
        flush_batch()


if __name__ == "__main__":
    main()
