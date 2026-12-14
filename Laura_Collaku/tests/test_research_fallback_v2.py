import json
import pytest
from cosmic_discovery import educational_automation as a

DOI='10.1234/abc'
TITLE='A study of binary stars'
REC={'source_id':'P1','publication':{'title':TITLE,'doi':DOI}}

def sample_html(doi=DOI, full=True):
    body='<h2>Introduction</h2><p>'+('Binary stars orbit a common centre of mass. '*90)+'</p>'
    if full: body+='<h2>Results</h2><table><tr><td>Mass</td><td>2.0</td></tr></table><h2>Conclusion</h2><p>Test.</p>'
    return (f'<meta name="citation_title" content="{TITLE}"><meta name="citation_doi" content="{doi}"><article>{body}</article>').encode()

def test_tex_titles():
    assert a.title_matches(r'{\em Gaia} Data Release 3','Gaia Data Release 3')

def test_html_sections():
    p=a.parse_article_html(sample_html(),TITLE,DOI,'https://example.org','test')
    assert p['format']=='html' and all('pdf_page' not in x for x in p['pages'])
    assert any('Mass | 2.0' in x['text'] for x in p['pages'])

def test_reject_abstract_and_wrong_doi():
    with pytest.raises(ValueError): a.parse_article_html(sample_html(full=False),TITLE,DOI,'https://example.org','test')
    with pytest.raises(ValueError): a.parse_article_html(sample_html(doi='10.1234/wrong'),TITLE,DOI,'https://example.org','test')

def test_direct_doi_fallback(monkeypatch):
    monkeypatch.setattr(a,'_acquire_v1',lambda r:(None,['old failure']))
    monkeypatch.setattr(a,'fetch',lambda *args:(sample_html(),'https://example.org/article'))
    p,err=a.acquire(REC)
    assert p['format']=='html' and err==['old failure']

def test_semantic_scholar_fallback(monkeypatch):
    monkeypatch.setattr(a,'_acquire_v1',lambda r:(None,[]))
    def fetch(url,*args):
        if url.startswith('https://doi.org'): raise ValueError('unavailable')
        if 'api.semanticscholar.org' in url:
            return json.dumps({'title':TITLE,'externalIds':{'DOI':DOI},'openAccessPdf':{'url':'https://example.org/paper.pdf'}}).encode(),url
        return b'%PDF-test',url
    monkeypatch.setattr(a,'fetch',fetch)
    monkeypatch.setattr(a,'parse_pdf',lambda data,title,url,doi,method:{'url':url,'retrieval_method':method})
    p,err=a.acquire(REC)
    assert p['retrieval_method']=='semantic_scholar_oa'

def test_existing_success_preserved(monkeypatch):
    monkeypatch.setattr(a,'_acquire_v1',lambda r:({'original':True},[]))
    monkeypatch.setattr(a,'fetch',lambda *args:pytest.fail('Unexpected request'))
    assert a.acquire(REC)[0]['original']

def test_html_inventory(tmp_path,monkeypatch):
    p=a.parse_article_html(sample_html(),TITLE,DOI,'https://example.org','test')
    monkeypatch.setattr(a,'acquire',lambda r:(p,[]))
    a.research({'publications':[REC]},tmp_path)
    row=json.loads((tmp_path/'automatic_research_inventory.json').read_text())[0]
    assert row['status']=='matched_html_text' and 'pdf_pages' not in row
