#!/usr/bin/env python3
"""Build local A4 category books with a source-bound printed contents page.

Needs requirements-books.txt in an isolated local environment. Never changes
recipe rows, individual source PDFs, shares or runtime services.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ALPHABET = 'абвгґдеєжзиіїйклмнопрстуфхцчшщьюя'


def page_starts(lengths, toc_pages):
    if type(toc_pages) is not int or toc_pages < 0:
        raise ValueError('TOC length must be a nonnegative integer')
    result, current = [], toc_pages + 1
    for length in lengths:
        if type(length) is not int or length < 1:
            raise ValueError('Recipe length must be a positive integer')
        result.append(current)
        current += length
    return result


def alphabetic_key(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    text = text.translate(str.maketrans({'ё': 'е', 'ы': 'и', 'э': 'е', 'ъ': 'ь'}))
    return tuple((0, int(c)) if c.isdigit() else (1, ALPHABET.index(c)) if c in ALPHABET
                 else (2, c) for c in text if c.isalnum())


def author_label(row):
    value = str(row.get('youtube_channel') or '').strip()
    if not value or value.casefold() in {'unknown', 'імпорт з onedrive'}:
        return 'Не вказаний', 'unavailable'
    # Use the channel's own supplied Latin brand for bilingual Korean names.
    # Never invent a personal author from a filename, Word creator or title match.
    display = re.sub(r'[\u3400-\u9fff\uac00-\ud7af]', '', value)
    display = ''.join(c for c in display if not (ord(c) > 0xffff and unicodedata.category(c) == 'So'))
    display = re.sub(r'\s+', ' ', display).strip()
    return display or value, 'recorded_channel'


def register_fonts():
    if 'RecipeBook' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont('RecipeBook', FONT))
        pdfmetrics.registerFont(TTFont('RecipeBookBold', BOLD))


def contents_pdf(entries, category, starts):
    register_fonts()
    supported = pdfmetrics.getFont('RecipeBook').face.charWidths
    for label in [category] + [e[key] for e in entries for key in ('title', 'author')]:
        if any(not c.isspace() and ord(c) not in supported for c in label):
            raise ValueError('Unsupported character in printed contents label')
    stream = BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=(595.276, 841.89), leftMargin=48,
                            rightMargin=48, topMargin=36, bottomMargin=48)
    heading = ParagraphStyle('title', fontName='RecipeBookBold', fontSize=18, leading=22)
    title = ParagraphStyle('dish', fontName='RecipeBook', fontSize=16, leading=19)
    author = ParagraphStyle('author', fontName='RecipeBook', fontSize=14, leading=17)
    page = ParagraphStyle('page', fontName='RecipeBook', fontSize=16, leading=19, alignment=2)
    story = [Paragraph(escape(category) + ' — Зміст', heading), Spacer(1, 8),
             Paragraph('Сторінки враховують цей зміст. Для відеорецептів указано канал джерела; '
                       '«Не вказаний» означає, що авторство не встановлено.', author), Spacer(1, 10)]
    data = [[Paragraph('Назва страви', author), Paragraph('Автор / канал', author), Paragraph('Стор.', author)]]
    for entry, number in zip(entries, starts):
        data.append([Paragraph(escape(entry['title']), title),
                     Paragraph(escape(entry['author']), author), Paragraph(str(number), page)])
    table = Table(data, colWidths=[290, 151, 58], repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('LINEBELOW', (0, 0), (-1, 0), .6, colors.black),
                               ('LINEBELOW', (0, 1), (-1, -1), .25, colors.lightgrey),
                               ('LEFTPADDING', (0, 0), (-1, -1), 2),
                               ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                               ('TOPPADDING', (0, 0), (-1, -1), 4),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    story.append(table)
    doc.build(story)
    return stream.getvalue()


def page_stamp(number, width, height):
    stream = BytesIO()
    c = canvas.Canvas(stream, pagesize=(width, height))
    c.setFont('RecipeBook', 14)
    c.drawString(54, 19, str(number))
    c.save()
    return PdfReader(BytesIO(stream.getvalue())).pages[0]


def build_category(entries, category, output):
    entries = sorted(entries, key=lambda e: (alphabetic_key(e['title']), e['id']))
    lengths = [e['pages'] for e in entries]
    front = 1
    for _ in range(12):
        starts = page_starts(lengths, front)
        toc_bytes = contents_pdf(entries, category, starts)
        actual = len(PdfReader(BytesIO(toc_bytes)).pages)
        if actual == front:
            break
        front = actual
    else:
        raise RuntimeError('Contents pagination did not converge')
    writer = PdfWriter()
    writer.append(PdfReader(BytesIO(toc_bytes)))
    index = []
    for entry, start in zip(entries, starts):
        assert len(writer.pages) + 1 == start
        reader = PdfReader(entry['pdf'])
        if len(reader.pages) != entry['pages']:
            raise ValueError('Recipe page count changed')
        writer.append(reader, import_outline=False)
        writer.add_outline_item(title=entry['title'], page_number=start - 1)
        index.append({**entry, 'start_page': start, 'last_page': start + entry['pages'] - 1})
    for n, page in enumerate(writer.pages, 1):
        page.merge_page(page_stamp(n, float(page.mediabox.width), float(page.mediabox.height)))
    book = output / f'Книга — {category} — R007.pdf'
    with book.open('wb') as f:
        writer.write(f)
    toc_writer = PdfWriter()
    for page in writer.pages[:front]:
        toc_writer.add_page(page)
    toc = output / f'Зміст — {category} — R007.pdf'
    with toc.open('wb') as f:
        toc_writer.write(f)
    receipt = {'category': category, 'recipes': len(entries), 'toc_pages': front,
               'pages': len(writer.pages), 'book': str(book.resolve()), 'toc': str(toc.resolve()),
               'book_sha256': hashlib.sha256(book.read_bytes()).hexdigest(),
               'toc_sha256': hashlib.sha256(toc.read_bytes()).hexdigest(), 'entries': index}
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--renders', type=Path, required=True)
    parser.add_argument('--overrides', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    rows = json.loads(args.snapshot.read_text())
    renders = {x['id']: x for x in map(json.loads, args.renders.read_text().splitlines())}
    overrides = json.loads(args.overrides.read_text())
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    groups = {}
    for row in rows:
        item = renders[row['id']]
        if hashlib.sha256(Path(item['pdf']).read_bytes()).hexdigest() != item['pdf_sha256']:
            raise ValueError('Source PDF hash changed')
        author, basis = author_label(row)
        groups.setdefault(row['category'], []).append({'id': row['id'],
            'title': overrides[str(row['id'])]['title'], 'author': author, 'author_basis': basis,
            'recorded_channel': row.get('youtube_channel'),
            'pdf': item['pdf'], 'pdf_sha256': item['pdf_sha256'], 'pages': item['pages']})
    results = []
    for category, entries in sorted(groups.items(), key=lambda x: alphabetic_key(x[0])):
        results.append(build_category(entries, category, output))
        print(json.dumps({k: results[-1][k] for k in ('category', 'recipes', 'toc_pages', 'pages')}, ensure_ascii=False), flush=True)
        (output / 'books-manifest.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
