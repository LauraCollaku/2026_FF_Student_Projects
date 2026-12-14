import pytest
from cosmic_discovery import educational_theory_library as lib
from cosmic_discovery import educational_engine_v3 as v3


def packet():
    p=v3.make_plan({'selection':{'main_id':'V* RU UMi'}},'binary')
    return {'chapter':p['chapters'][1], 'identity':{'selection':{'main_id':'V* RU UMi'}}, 'textbooks':[{'source_id':'T1001','book_title':'Example reference','pdf_page':12,'passage':'Source excerpt'}]}


def theory(extra=''):
    return '### General scientific theory\n\n'+('General physical reasoning. '*50)+'[T1001] '+extra+'\n\n### Applying the science to this discovery\nRU UMi [A0]'


def test_draft_not_reused(tmp_path):
    p=packet(); path=lib.harvest(theory(),p,tmp_path)
    assert path.exists() and not lib.attach(p,tmp_path)


def test_approved_reuse_and_source_remapping(tmp_path):
    p=packet(); path=lib.harvest(theory(),p,tmp_path)
    lib.approve(path.stem,'Test reviewer',tmp_path)
    assert lib.attach(p,tmp_path)
    body=lib.combine('### Applying the science to this discovery\nExample [A0]',p)
    assert '[T900000]' in body and '[T1001]' not in body
    assert any(s['source_id']=='T900000' for s in p['textbooks'])

@pytest.mark.parametrize('bad',['RU UMi','[A0]','[P1]','[T999]'])
def test_object_or_unknown_sources_not_harvested(bad):
    assert lib.candidate(theory(bad),packet()) is None


def test_changed_curriculum_not_reused(tmp_path):
    p=packet(); path=lib.harvest(theory(),p,tmp_path); lib.approve(path.stem,'Reviewer',tmp_path)
    p['chapter']['concepts'].append('New concept')
    assert not lib.attach(p,tmp_path)


def test_tampered_draft_rejected(tmp_path):
    path=lib.harvest(theory(),packet(),tmp_path)
    item=v3.load(path); item['theory']+='Changed'; v3.write_json(path,item)
    with pytest.raises(ValueError): lib.approve(path.stem,'Reviewer',tmp_path)


def test_context_budget_keeps_fresh_evidence(tmp_path):
    p=packet(); path=lib.harvest(theory(),p,tmp_path); lib.approve(path.stem,'Reviewer',tmp_path)
    p['large']='x'*215000
    assert not lib.attach(p,tmp_path) and 'reusable_theory' not in p


def test_duplicate_theory_rejected(tmp_path):
    p=packet(); path=lib.harvest(theory(),p,tmp_path); lib.approve(path.stem,'Reviewer',tmp_path); lib.attach(p,tmp_path)
    with pytest.raises(ValueError): lib.combine(theory(),p)
