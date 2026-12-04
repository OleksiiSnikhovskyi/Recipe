#!/usr/bin/env python3
"""Replace requested existing Recipe PDFs with backed-up, validated renders.

Explicit --apply is required. No workflows, notifications, shares or services
are changed. Preserves the current remote filenames and existing share links.
"""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path

import requests
from psycopg2.extras import Json

import generate_docx as generator
import nextcloud_uploader as cloud
from review_print_library import digest


def bound_remote_paths(row, bindings=None):
    if bindings is None:
        return cloud.build_remote_paths({"recipe_id": row["id"], "title": row["title"], "category": row["category"]})
    remote = bindings.get(str(row["id"]))
    if not remote:
        raise ValueError("Existing remote paths not resolved")
    paths = []
    for kind in ("docx", "pdf"):
        path = remote.get("remote_" + kind + "_path", "")
        parts = Path(path).parts
        if (not path.startswith(cloud.NEXTCLOUD_RECIPE_FOLDER.rstrip("/") + "/")
                or ".." in parts or not Path(path).name.startswith(f"{row['id']} - ")
                or not path.endswith("." + kind)):
            raise ValueError("Remote path outside the bound recipe")
        paths.append(Path(path))
    if paths[0].with_suffix("") != paths[1].with_suffix(""):
        raise ValueError("DOCX and PDF are not the same recipe path")
    return remote


def replace_pair(session, row, rendered, output, journal, bindings=None):
    remote = bound_remote_paths(row, bindings)
    prepared = []
    for kind in ("docx", "pdf"):
        path = Path(rendered[kind])
        if digest(path) != rendered[kind + "_sha256"]:
            raise ValueError("Rendered file changed")
        url = cloud.remote_path_to_webdav_url(remote["remote_" + kind + "_path"])
        response = session.get(url, timeout=120)
        if response.status_code != 200 or not response.headers.get("ETag"):
            raise RuntimeError(f"Remote baseline unavailable: {kind} HTTP {response.status_code}")
        # A manual remote edit may predate this GET and therefore still pass
        # If-Match. Do not overwrite it using an older local recipe edition.
        if row.get(kind + "_path"):
            source_path = Path(row[kind + "_path"])
            if not source_path.is_absolute():
                source_path = Path(__file__).resolve().parents[1] / source_path
            if hashlib.sha256(response.content).hexdigest() != digest(source_path):
                raise RuntimeError(f"Remote source changed since local edition: {kind}")
        baseline = output / "remote-originals" / str(row["id"]) / ("original." + kind)
        baseline.parent.mkdir(parents=True, exist_ok=True)
        # Never overwrite an earlier backup on resume.
        if not baseline.exists():
            baseline.write_bytes(response.content)
        receipt = {"kind": kind, "remote_path": remote["remote_" + kind + "_path"],
                   "baseline_sha256": digest(baseline), "current_sha256": hashlib.sha256(response.content).hexdigest(),
                   "etag": response.headers["ETag"], "new_sha256": rendered[kind + "_sha256"]}
        prepared.append((kind, path, url, response.headers["ETag"], receipt))
    journal.write(json.dumps({"id": row["id"], "status": "PREPARED", "files": [x[4] for x in prepared]}, ensure_ascii=False) + "\n")
    journal.flush()
    for kind, path, url, etag, receipt in prepared:
        # A failed/ambiguous write stops the batch. Baselines and PREPARED
        # journal remain available for explicit reconciliation; no blind retries.
        response = session.put(url, data=path.read_bytes(), headers={"If-Match": etag,
                               "Content-Type": "application/pdf" if kind == "pdf" else
                               "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}, timeout=120)
        if response.status_code not in (200, 201, 204):
            raise RuntimeError(f"Conditional upload failed: {kind} HTTP {response.status_code}")
        verified = session.get(url, timeout=120)
        if verified.status_code != 200 or hashlib.sha256(verified.content).hexdigest() != rendered[kind + "_sha256"]:
            raise RuntimeError(f"Readback verification failed: {kind}")
        journal.write(json.dumps({"id": row["id"], "status": "FILE_VERIFIED", "kind": kind,
                                  "sha256": rendered[kind + "_sha256"]}) + "\n")
        journal.flush()


def reviewed_content(row, review):
    """Validate before remote writes; keep original document text immutable."""
    review = review or {}
    result = {"title": review.get("title", row["title"]),
              "description": review.get("description", row.get("description")),
              "ingredients": review.get("ingredients", row["ingredients"]),
              "steps": review.get("steps", row["steps"]),
              "recipe_text": row["recipe_text"]}
    if not review:
        return result
    try:
        structured = json.loads(row["recipe_text"])
    except (ValueError, TypeError):
        if row.get("transcript_source") != "onedrive_document":
            raise ValueError("Invalid structured recipe source") from None
        return result
    if not isinstance(structured, dict):
        raise ValueError("Structured recipe source must be an object")
    if review.get("title") and review["title"] != row["title"]:
        source = structured.get("source")
        if not isinstance(source, dict):
            source = {}
        source.setdefault("original_title", row["title"])
        structured["source"] = source
    for key in ("title", "ingredients", "steps", "description", "servings", "cook_time_minutes", "prep_time_minutes", "total_time_minutes"):
        if key in review:
            structured[key] = review[key]
    result["recipe_text"] = json.dumps(structured, ensure_ascii=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    if not args.apply:
        parser.error("Explicit --apply required to replace existing documents")
    for name in ("recipe-db-before.dump", "original-documents.tar.gz", "original-documents-manifest.json"):
        if not (output / name).is_file():
            raise RuntimeError("Required verified backup missing")
    rows = json.loads((output / "recipes-baseline.json").read_text())
    rows.sort(key=lambda x: (x.get("created_at") or "", x["id"]), reverse=True)
    reviews = json.loads((output / "reviewed-patches.json").read_text())
    binding_file = output / "remote-paths.json"
    bindings = json.loads(binding_file.read_text()) if binding_file.exists() else None
    rendered = {}
    for line in (output / "render-manifest.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item["status"] == "RENDERED":
            for kind in ("docx", "pdf"):
                item[kind] = str(Path(item[kind]).resolve())
            rendered[item["id"]] = item
    log = output / "publish-manifest.jsonl"
    completed = set()
    if log.exists():
        for line in log.read_text().splitlines():
            item = json.loads(line)
            if item["status"] in ("PUBLISHED", "LOCAL_ONLY"):
                completed.add(item["id"])
    session = requests.Session()
    session.auth = (cloud.NEXTCLOUD_USER, cloud.NEXTCLOUD_PASSWORD)
    if not all(session.auth) or not cloud.NEXTCLOUD_DAV_USER:
        raise RuntimeError("Existing Recipe credentials unavailable")
    with (output / "publish.lock").open("w") as lock, log.open("a") as journal:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        count = 0
        for row in rows:
            if row["id"] in completed:
                continue
            if args.limit and count >= args.limit:
                break
            if row["id"] not in rendered:
                raise RuntimeError(f"No validated render for recipe {row['id']}")
            recipe_id = row["id"]
            try:
                with generator.db_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute("SELECT * FROM recipes WHERE id=%s FOR UPDATE NOWAIT", (recipe_id,))
                        current = cursor.fetchone()
                        for key in ("video_id", "title", "category", "ingredients", "steps", "recipe_text", "docx_path", "pdf_path"):
                            if current[key] != row[key]:
                                raise RuntimeError(f"Recipe {recipe_id} changed since snapshot: {key}")
                        review = reviews.get(str(recipe_id))
                        content = reviewed_content(row, review)
                        local_only = not row.get("nextcloud_docx_url") and not row.get("nextcloud_pdf_url")
                        if not local_only:
                            replace_pair(session, row, rendered[recipe_id], output, journal, bindings)
                        cursor.execute("""UPDATE recipes SET title=%s, description=%s, ingredients=%s, steps=%s, recipe_text=%s,
                                          docx_path=%s, pdf_path=%s, updated_at=NOW() WHERE id=%s""",
                                       (content["title"], content["description"],
                                        Json(content["ingredients"]), Json(content["steps"]), content["recipe_text"], rendered[recipe_id]["docx"],
                                        rendered[recipe_id]["pdf"], recipe_id))
                result = {"id": recipe_id, "status": "LOCAL_ONLY" if local_only else "PUBLISHED", "reviewed": bool(review),
                          "pdf_sha256": rendered[recipe_id]["pdf_sha256"]}
                journal.write(json.dumps(result) + "\n")
                journal.flush()
                print(json.dumps(result), flush=True)
                count += 1
            except Exception as exc:
                journal.write(json.dumps({"id": recipe_id, "status": "STOPPED_REVIEW_REQUIRED", "error_type": type(exc).__name__}) + "\n")
                journal.flush()
                raise


if __name__ == "__main__":
    main()
