import sys
from pathlib import Path
import pytest
pytest.importorskip('pypdf')
pytest.importorskip('reportlab')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build_category_books as books


def test_starts_include_front_matter_and_reject_boolean_lengths():
    assert books.page_starts([1,2,3],4)==[5,6,8]
    assert books.page_starts([],0)==[]
    for lengths,front in [([True],0),([0],1),([1],True),([1],-1)]:
        with pytest.raises(ValueError):books.page_starts(lengths,front)


def test_unknown_import_source_is_never_presented_as_author():
    assert books.author_label({'youtube_channel':'Імпорт з OneDrive'})==('Не вказаний','unavailable')
    assert books.author_label({'youtube_channel':'Cooking tree 쿠킹트리'})==('Cooking tree','recorded_channel')
    assert books.author_label({'youtube_channel':'СМАЧНА ЗДОРОВА ЇЖА 🥑'})==('СМАЧНА ЗДОРОВА ЇЖА','recorded_channel')


def test_ukrainian_alphabet_and_duplicate_title_stability():
    values=['Яблука','Їжа','Ікра','Гарбуз','Ґалета','Єжевика','Еклери']
    assert sorted(values,key=books.alphabetic_key)==['Гарбуз','Ґалета','Еклери','Єжевика','Ікра','Їжа','Яблука']


def test_real_book_offsets_and_numbers(tmp_path):
    from reportlab.pdfgen import canvas
    from pypdf import PdfReader
    entries=[]
    for i,length in [(1,2),(2,1)]:
        path=tmp_path/f'{i}.pdf';c=canvas.Canvas(str(path))
        for n in range(length):c.drawString(60,700,f'Recipe{i} page{n+1}');c.showPage()
        c.save();entries.append({'id':i,'title':'Борщ'if i==1 else'Аджика','author':'Не вказаний','author_basis':'unavailable','pdf':str(path),'pages':length})
    result=books.build_category(entries,'Перші страви',tmp_path)
    pdf=PdfReader(result['book']);assert result['toc_pages']==1 and len(pdf.pages)==4
    assert [(e['id'],e['start_page'])for e in result['entries']]==[(2,2),(1,3)]
    assert 'Recipe2' in pdf.pages[1].extract_text()
    assert 'Recipe1' in pdf.pages[2].extract_text()
    assert len(PdfReader(result['toc']).pages)==1


def test_unsupported_contents_glyph_fails_before_pdf_export():
    with pytest.raises(ValueError, match="Unsupported character"):
        books.contents_pdf([{"title":"Страва 🥑","author":"Канал"}],"Десерти",[2])
