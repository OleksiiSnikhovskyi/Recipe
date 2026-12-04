#!/usr/bin/env python3
"""Offline compact Recipe print export; no DB, share or runtime mutations.

Each recipe is rendered at 16 pt first. Only recipes over two pages get a
second render with 14 pt prose; ingredient cells remain 16 pt in both.
Reviewed display overrides never change the canonical recipe rows.
"""
import argparse
import hashlib
import json
from pathlib import Path

import generate_docx
import review_print_library as review


def select_render(normal, compact=None):
    if normal['pages'] <= 2:
        return normal
    if compact is None:
        raise ValueError('Long recipe requires its 14 pt candidate')
    if compact['id'] != normal['id']:
        raise ValueError('Font candidates belong to different recipes')
    return compact if compact['pages'] <= normal['pages'] else normal


def binding(row, override):
    files = (Path(__file__), Path(generate_docx.__file__), Path(review.__file__))
    payload = json.dumps({'row': row, 'display': override}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256((payload + ''.join(review.digest(x) for x in files)).encode()).hexdigest()


def build(rows, overrides, root, output, batch_size=20):
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True, mode=0o700)
    photos = review.load_photo_map(root / 'logs/onedrive_photo_backfill.jsonl')
    videos = review.load_youtube_map(root / 'logs/youtube_match.jsonl')
    cache_file = output / 'layout-renders.jsonl'
    cached = {}
    if cache_file.exists():
        for line in cache_file.read_text().splitlines():
            item = json.loads(line)
            cached[(item['id'], item['body_font_pt'])] = item
    inputs = {r['id']: binding(r, overrides.get(str(r['id']), {})) for r in rows}

    def valid(item, row):
        return (item and item.get('input_sha256') == inputs[row['id']]
                and all(Path(item[k]).is_file() and review.digest(item[k]) == item[k + '_sha256']
                        for k in ('docx', 'pdf')))

    def render_pass(selected, font):
        pending = [r for r in selected if not valid(cached.get((r['id'], font)), r)]
        folder = output / f'font-{font}'
        folder.mkdir(exist_ok=True)
        with cache_file.open('a') as journal:
            for start in range(0, len(pending), batch_size):
                prepared = [review.render(r, None, root, folder, photos, videos, convert=False,
                                          body_font_pt=font,
                                          print_overrides=overrides.get(str(r['id'])))
                            for r in pending[start:start + batch_size]]
                results = review.convert_batch(prepared)
                for item in results:
                    if item['status'] != 'RENDERED':
                        raise RuntimeError(f"PDF conversion failed for recipe {item['id']}")
                    item['input_sha256'] = inputs[item['id']]
                    cached[(item['id'], font)] = item
                    journal.write(json.dumps(item, ensure_ascii=False) + '\n')
                    journal.flush()
                print(json.dumps({'font': font, 'completed': min(start + batch_size, len(pending)),
                                  'pending_in_pass': len(pending)}), flush=True)

    render_pass(rows, 16)
    long_rows = [r for r in rows if cached[(r['id'], 16)]['pages'] > 2]
    render_pass(long_rows, 14)
    chosen = [select_render(cached[(r['id'], 16)], cached.get((r['id'], 14))) for r in rows]
    (output / 'render-manifest.jsonl').write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in chosen))
    (output / 'page-exceptions.json').write_text(json.dumps(
        [{'id': x['id'], 'pages': x['pages'], 'body_font_pt': x['body_font_pt']} for x in chosen if x['pages'] > 2],
        ensure_ascii=False, indent=2))
    summary = {'recipes': len(chosen), 'normal_16pt_over_two': len(long_rows),
               'selected_14pt': sum(x['body_font_pt'] == 14 for x in chosen),
               'over_two_pages': sum(x['pages'] > 2 for x in chosen),
               'total_pages': sum(x['pages'] for x in chosen)}
    (output / 'layout-summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary), flush=True)
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--overrides', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--ids', type=int, nargs='*')
    args = parser.parse_args()
    rows = json.loads(args.snapshot.read_text())
    if args.ids:
        rows = [r for r in rows if r['id'] in args.ids]
        if len(rows) != len(set(args.ids)):
            raise ValueError('Pilot ID missing from snapshot')
    build(rows, json.loads(args.overrides.read_text()), Path(__file__).resolve().parents[1], args.output)


if __name__ == '__main__':
    main()
