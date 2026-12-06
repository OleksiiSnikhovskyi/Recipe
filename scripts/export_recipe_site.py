#!/usr/bin/env python3
"""Export a bounded, offline recipe catalogue; never expose DB/runtime secrets."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
from urllib.parse import urlsplit, urlencode

from docx import Document
from PIL import Image, ImageOps
import generate_docx as generator
from regenerate_all_documents import load_youtube_map
from review_print_library import audit


CATEGORY_ORDER = ['Випічка', 'Другі страви', 'Десерти', 'Закуски', 'Салати', 'Перші страви', 'Напої', 'Консервація', 'Інше']


def allowed_url(value, hosts):
    value = str(value or '')
    parsed = urlsplit(value)
    return value if parsed.scheme == 'https' and parsed.hostname in hosts and not parsed.username and not parsed.password else ''


def export(snapshot, renders, overrides, destination, project_root):
    destination.mkdir(parents=True, exist_ok=True)
    source = project_root / 'web/recipe-site'
    for filename in ('index.html', 'app.js', 'styles.css'):
        shutil.copyfile(source / filename, destination / filename)
    assets = destination / 'assets'
    photos = assets / 'photos'
    photos.mkdir(parents=True, exist_ok=True)
    shutil.copyfile('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', assets / 'DejaVuSans.ttf')
    (assets / 'recipe.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="18" fill="#254d35"/><text x="19" y="47" font-family="Georgia,serif" font-size="53" font-style="italic" fill="white">r</text></svg>')
    rows = json.loads(snapshot.read_text())
    rendered = {r['id']: r for r in json.loads(renders.read_text())}
    display = json.loads(overrides.read_text())
    videos = load_youtube_map(project_root / 'logs/youtube_match.jsonl')
    recipes, photo_count = [], 0
    for row in rows:
        recipe = generator.recipe_from_db_row(row)
        ingredients = []
        for item in recipe['ingredients']:
            name, quantity, unit, notes = next(iter(generator.iter_ingredients([item])))
            component = generator.ingredient_component(item)
            if component and isinstance(item, dict) and not item.get('component'):
                notes = ''
            amount = 'не вказано' if quantity is None and not unit else str(quantity) if quantity is not None else ''
            ingredients.append({'name': ' '.join(str(name or '').split()),
                                'notes': ' '.join(str(notes or '').split()),
                                'amount': ' '.join(part for part in (amount, str(unit or '')) if part),
                                'component': component})
        docx = Path(rendered[row['id']]['docx'])
        if hashlib.sha256(docx.read_bytes()).hexdigest() != rendered[row['id']]['docx_sha256']:
            raise ValueError('Reviewed source document changed')
        photo = ''
        document = Document(docx)
        for shape in document.inline_shapes:
            if shape.width / 914400 < 3:
                continue
            embed = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
            part = document.part.related_parts[embed]
            blob = part.blob
            filename = hashlib.sha256(blob).hexdigest() + '.webp'
            target = photos / filename
            if not target.exists():
                with Image.open(BytesIO(blob)) as image:
                    image = ImageOps.exif_transpose(image).convert('RGB')
                    image.thumbnail((1000, 800))
                    image.save(target, 'WEBP', quality=82, method=4)
            photo = './assets/photos/' + filename
            photo_count += 1
            break
        channel = str(row.get('youtube_channel') or '').strip()
        if channel.casefold() in {'імпорт з onedrive', 'unknown'}:
            channel = ''
        steps = []
        for step in generator.compact_steps(recipe['steps']):
            if isinstance(step, dict):
                text = str(step.get('instruction') or '')
                for key in ('duration', 'notes'):
                    if step.get(key):
                        text += ' (' + str(step[key]) + ')'
            else:
                text = str(step)
            if text.strip():
                steps.append(text.strip())
        minutes = recipe.get('cook_time_minutes')
        if not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or minutes <= 0:
            minutes = None
        recipes.append({'id': row['id'], 'title': display[str(row['id'])]['title'],
                        'description': display[str(row['id'])].get('description') or '',
                        'category': row['category'], 'channel': channel,
                        'ingredients': ingredients, 'steps': steps, 'image': photo,
                        'minutes': minutes, 'servings': recipe.get('servings'),
                        'warning': 'Неповний рецепт: перед приготуванням звірте склад і кроки з оригіналом.' if {'missing_ingredients', 'unstructured_ingredients', 'untranslated_east_asian_text', 'missing_steps', 'incomplete_steps'}.intersection(audit(row)['flags']) else '',
                        'video': allowed_url(videos.get(row['id']) or row.get('youtube_url'), {'www.youtube.com', 'youtube.com', 'youtu.be'}),
                        'pdf': allowed_url(row.get('nextcloud_pdf_url'), {'nextcloud.csc-ua.tech'})})
    # Snapshot order is newest first and remains the default website order.
    counts = Counter(r['category'] for r in recipes)
    categories = [{'name': name, 'count': count, 'book': 'https://nextcloud.csc-ua.tech/index.php/apps/files/?' + urlencode({'dir': '/Documents/Recipe/' + name})}
                  for name, count in sorted(counts.items(), key=lambda item: (CATEGORY_ORDER.index(item[0]) if item[0] in CATEGORY_ORDER else len(CATEGORY_ORDER), item[0]))]
    payload = {'updated': datetime.now(timezone.utc).date().isoformat(), 'recipes': recipes, 'categories': categories}
    (destination / 'data').mkdir(exist_ok=True)
    (destination / 'data/recipes.json').write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
    return {'recipes': len(recipes), 'photos': photo_count, 'unique_images': len(list(photos.glob('*.webp'))),
            'categories': len(categories), 'raw_source_exported': False, 'database_credentials_exported': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('snapshot', 'renders', 'overrides', 'destination'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(export(args.snapshot, args.renders, args.overrides, args.destination, Path(__file__).resolve().parents[1])))
