#!/usr/bin/env python3
"""Read-only, source-bound quantity checks. Never grants full recipe approval.

Exact quantity/name matches are a mechanical check, not verification of cooking
semantics. Proposed repairs always remain pending primary source review.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import unicodedata


VULGAR = {"½": "1/2", "¼": "1/4", "¾": "3/4", "⅓": "1/3", "⅔": "2/3",
          "⅛": "1/8", "⅜": "3/8", "⅝": "5/8", "⅞": "7/8"}
FRACTION = "[" + "".join(VULGAR) + "]"
SINGLE = rf"(?:\d+\s+\d+\s*/\s*\d+|\d+\s*{FRACTION}|\d+\s*/\s*\d+|\d+(?:[.,]\d+)?|{FRACTION})"
NUMBER = rf"(?P<first>{SINGLE})(?:\s*[-–—~]\s*(?P<last>{SINGLE}))?"
UNITS = [
    ("tbsp", r"ст\.?\s*л\.?|столов(?:а|і|ая|ые|их|ой|ої)\s+лож(?:ка|ки|ок|ек)|tablespoons?|tbsp"),
    ("tsp", r"ч\.?\s*л\.?|чайн(?:а|і|ая|ые|их|ой|ої)\s+лож(?:ка|ки|ок|ек)|teaspoons?|tsp"),
    ("kg", r"кіло?грам(?:ів|и|а)?|килограмм(?:ов|а|ы)?|кг\.?|kilograms?|kg"),
    ("g", r"грам(?:мов|ма|мы|м|ів|и|а)?|гр\.?|г|grams?|g"),
    ("ml", r"мілілітр(?:ів|и|а)?|миллилитр(?:ов|а|ы)?|мл\.?|millilit(?:er|re)s?|ml"),
    ("l", r"літр(?:ів|и|а)?|литр(?:ов|а|ы)?|л\.?|lit(?:er|re)s?|l"),
    ("glass", r"мірн(?:а|і|их|ої)\s+склянк(?:а|и|ок)|мерн(?:ый|ых)\s+стакан(?:а|ов)?|склянк(?:а|и|ок)|стакан(?:а|и|ов|ы)?"),
    ("cup", r"чашк(?:а|и|ок|ек)|cups?"),
    ("spoon", r"ложк(?:а|и|ок)|ложек|spoons?"),
    ("clove", r"зубчик(?:ів|и|а|ов)?|зуб\.?|cloves?"),
    ("count", r"штук(?:и|а)?|шт\.?|яєць|яйця|яйце|яиц|яйца|яйцо|білк(?:и|ів|а)|белк(?:и|ов|а)|жовтк(?:и|ів|а)|желтк(?:и|ов|а)|eggs?"),
]
UNIT = "|".join(rf"(?P<u{n}>{pattern})" for n, (_, pattern) in enumerate(UNITS))
AMOUNT = re.compile(rf"(?<![\w/.,]){NUMBER}\s*(?:{UNIT})(?![A-Za-zА-Яа-яІіЇїЄєҐґ])", re.I)


def number(value: str) -> Fraction:
    value = value.strip().replace(",", ".")
    if value[-1:] in VULGAR:
        return Fraction(value[:-1].strip() or "0") + Fraction(VULGAR[value[-1]])
    mixed = re.fullmatch(r"(\d+)\s+(\d+\s*/\s*\d+)", value)
    if mixed:
        return Fraction(mixed[1]) + Fraction(re.sub(r"\s", "", mixed[2]))
    return Fraction(re.sub(r"\s", "", value))


def unit_key(value: str) -> str | None:
    for canonical, pattern in UNITS:
        if re.fullmatch(pattern, str(value).strip(), re.I):
            return canonical
    return None


def source_amounts(text: str) -> list[dict]:
    result = []
    for match in AMOUNT.finditer(text):
        first = number(match["first"])
        last = number(match["last"]) if match["last"] else None
        idx = next(n for n in range(len(UNITS)) if match[f"u{n}"] is not None)
        result.append({"raw": match[0], "quantity": float(first) if last is None else None,
                       "quantity_exact": str(first) if last is None else None,
                       "range_exact": [str(first), str(last)] if last is not None else None,
                       "unit": UNITS[idx][0], "unit_raw": match[f"u{idx}"],
                       "start": match.start(), "end": match.end(),
                       "number_end": match.end("last") if last is not None else match.end("first")})
    return result


def normalized(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text)).casefold()
    return re.sub(r"\s+", " ", re.sub(r"[^\w]+", " ", text)).strip()


ALIASES = {
    "цукор": ["цукру", "сахар", "сахара", "sugar"],
    "цукрова пудра": ["сахарная пудра", "сахарной пудры", "icing sugar", "powdered sugar"],
    "борошно": ["борошна", "мука", "муки", "flour"],
    "мигдальне борошно": ["миндальная мука", "миндальной муки", "almond flour"],
    "яйця": ["яйце", "яєць", "яиц", "яйца", "яйцо", "egg", "eggs"],
    "молоко": ["молока", "milk"], "вода": ["води", "воды", "water"],
    "сіль": ["солі", "соль", "соли", "salt"],
    "масло": ["масла", "butter"],
    "сметана": ["сметани", "сметаны", "sour cream"],
    "какао порошок": ["какао", "какао порошка", "cocoa powder"],
    "розпушувач": ["порошок до печива", "разрыхлитель", "разрыхлителя", "baking powder"],
}
NAME_MAP = {normalized(alias): canonical for canonical, aliases in ALIASES.items()
            for alias in [canonical, *aliases]}


def name_key(text: str) -> str:
    value = normalized(text)
    return NAME_MAP.get(value, value)


def without_amount(line: str, item: dict) -> str:
    # An egg/white/yolk noun is both a unit and the ingredient name.
    noun_unit = item["unit"] == "count" and not re.fullmatch(r"шт\.?|штук(?:и|а)?", item["unit_raw"], re.I)
    end = item["number_end"] if noun_unit else item["end"]
    text = line[:item["start"]] + " " + line[end:]
    text = re.sub(r"^\s*(?:[-•*]+\s*|\d+[.)]\s+)", "", text)
    return text.strip(" \t.,:;–—-")


def signature(item: dict) -> tuple:
    scale = 1000 if item["unit"] in ("kg", "l") else 1
    kind = {"kg": "g", "l": "ml"}.get(item["unit"], item["unit"])
    values = item.get("range_exact") or [item.get("quantity_exact")]
    return kind, tuple(str(Fraction(x) * scale) for x in values)


def target_amount(item: dict) -> dict | None:
    canonical = unit_key(item.get("unit", ""))
    if not canonical:
        return None
    quantity = item.get("quantity")
    if quantity is not None and not isinstance(quantity, bool):
        try:
            return {"unit": canonical, "quantity_exact": str(Fraction(str(quantity))), "range_exact": None}
        except (ValueError, ZeroDivisionError):
            return None
    note = str(item.get("notes") or "")
    if note.lower().startswith("кількість у джерелі:"):
        tokens = source_amounts(note.split(":", 1)[1] + " " + item.get("unit", ""))
        if len(tokens) == 1:
            return tokens[0]
    return None


def ingredient_section(source: str) -> tuple[list[tuple[int, str]], bool]:
    lines = list(enumerate(source.splitlines()))
    start = None
    for idx, line in lines:
        clean = re.sub(r"^[\W\d_]+", "", line).strip()
        if re.match(r"^(?:інгредієнти|ингредиенты|ingredients|продукты|продукти)\b", clean, re.I):
            start = idx + 1
            break
    end = len(lines)
    if start is not None:
        for idx, line in lines[start:]:
            clean = re.sub(r"^[\W\d_]+", "", line).strip()
            if re.match(r"^(?:приготування|приготовление|спосіб приготування|способ приготовления|пошаговая инструкция|покрокова інструкція|directions|method|instructions|preparation)\b", clean, re.I):
                end = idx
                break
    return lines[start or 0:end], start is not None


def audit_recipe(row: dict, source: dict) -> dict:
    text = source["source"]
    lines, explicit_section = ingredient_section(text)
    evidence = []
    for line_id, line in lines:
        amounts = source_amounts(line)
        if len(amounts) == 1:
            item = amounts[0]
            evidence.append({**item, "line_id": line_id, "quote": line,
                             "name": without_amount(line, item)})
    all_signatures = Counter(signature(item) for item in source_amounts(text))
    items, proposals, flags = [], [], []
    ingredients = row.get("ingredients") or []
    if not ingredients:
        flags.append("NO_STRUCTURED_INGREDIENTS")
    for idx, ingredient in enumerate(ingredients):
        if not isinstance(ingredient, dict):
            flags.append("NON_OBJECT_INGREDIENT")
            continue
        amount = target_amount(ingredient)
        keys = {name_key(ingredient.get("name", "")),
                name_key(str(ingredient.get("name", "")) + " " + str(ingredient.get("notes", "")))}
        exact = [e for e in evidence if name_key(e["name"]) in keys and amount
                 and signature(e) == signature(amount)]
        if exact:
            status = "EXACT_NAME_AND_AMOUNT_LINE"
        elif amount and all_signatures[signature(amount)]:
            status = "AMOUNT_LITERAL_EXISTS_NAME_NEEDS_REVIEW"
        elif amount:
            status = "OUTPUT_AMOUNT_NOT_FOUND"
        else:
            status = "UNKNOWN_AMOUNT_OR_UNIT"
        entry = {"index": idx, "name": ingredient.get("name"), "quantity": ingredient.get("quantity"),
                 "unit": ingredient.get("unit"), "status": status, "source_matches": exact}
        if status == "OUTPUT_AMOUNT_NOT_FOUND":
            flags.append("OUTPUT_AMOUNT_NOT_FOUND")
        embedded = source_amounts(ingredient.get("name", ""))
        if len(embedded) == 1 and amount and signature(embedded[0]) != signature(amount):
            raw_name = without_amount(ingredient["name"], embedded[0])
            bound = [e for e in evidence if name_key(e["name"]) == name_key(raw_name)
                     and signature(e) == signature(embedded[0])]
            if len(bound) == 1:
                flags.append("EMBEDDED_AMOUNT_CONTRADICTS_FIELDS")
                proposals.append({"ingredient_index": idx, "old": ingredient,
                                  "proposed_name": raw_name, "amount": embedded[0],
                                  "source": bound[0], "status": "PENDING_PRIMARY_REVIEW"})
        items.append(entry)
    if not source.get("source_available"):
        flags.append("SOURCE_UNAVAILABLE")
    if not explicit_section:
        flags.append("NO_EXPLICIT_INGREDIENT_SECTION")
    if re.search(r"[\u3400-\u9fff\uac00-\ud7af]", str(row.get("title", ""))):
        flags.append("EAST_ASIAN_TITLE")
    steps = row.get("steps") or []
    if not steps or re.search(r"дописати вручну|були відхилені|LLM|не вдалося", str(steps), re.I):
        flags.append("METHOD_INCOMPLETE")
    return {"id": row["id"], "title": row["title"], "source_sha256": source["source_sha256"],
            "source_kind": source["source_kind"], "source_available": source["source_available"],
            "flags": sorted(set(flags)), "items": items, "proposals": proposals,
            "source_amount_line_count": len(evidence), "source_amount_lines": evidence,
            "status": "CHECKED_DIMENSIONS_ONLY_NOT_FULL_APPROVAL"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = json.loads(args.snapshot.read_text())
    sources = {x["id"]: x for x in json.loads(args.sources.read_text())}
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    results = [audit_recipe(row, sources[row["id"]]) for row in rows]
    (output / "quantity-audit.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))
    summary = {"recipes_checked": len(results), "source_available": sum(x["source_available"] for x in results),
               "flags": dict(Counter(flag for x in results for flag in x["flags"])),
               "item_statuses": dict(Counter(item["status"] for x in results for item in x["items"])),
               "proposal_count": sum(len(x["proposals"]) for x in results), "full_recipe_approval": False,
               "source_bundle_sha256": hashlib.sha256(args.sources.read_bytes()).hexdigest()}
    (output / "quantity-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
