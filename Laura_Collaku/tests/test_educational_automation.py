from types import SimpleNamespace
import pytest
from cosmic_discovery import educational_automation as a


def evidence():
    return {'selection':{'main_id':'Test binary','archive_type':'EB*'},'publications':[]}


def args(**kw):
    defaults=dict(generate=False,educational_budget_usd=None,chapter_tokens=8000,educational_offline=True,educational_refresh_papers=False,educational_max_new_chapters=None)
    defaults.update(kw); return SimpleNamespace(**defaults)


def test_automatic_offline_plan(tmp_path):
    status=a.run(evidence(),tmp_path,args(),None)
    assert status['planned_chapters']>5
    assert not status['all_chapters_written']
    assert (tmp_path/'educational_v3/plan.json').exists()


def test_budget_does_not_reset(tmp_path):
    ledger=SimpleNamespace(get_spending_summary=lambda:{'committed_cost_microusd':100000})
    assert a.total_cap(tmp_path,ledger,1)==1100000
    ledger.get_spending_summary=lambda:{'committed_cost_microusd':500000}
    assert a.total_cap(tmp_path,ledger,1)==1100000


def test_invalid_budget(tmp_path):
    with pytest.raises(ValueError): a.total_cap(tmp_path,None,0)


def test_missing_authorization(tmp_path):
    with pytest.raises(ValueError): a.run(evidence(),tmp_path,args(generate=True),None)


def test_paper_cache(tmp_path,monkeypatch):
    e=evidence(); e['publications']=[{'source_id':'P1','publication':{'title':'An astronomical study','doi':'10.1234/abc'}}]
    calls=[]
    monkeypatch.setattr(a,'acquire',lambda r:(calls.append(r) or None,['unavailable']))
    assert a.research(e,tmp_path)=={}
    assert a.research(e,tmp_path)=={}
    assert len(calls)==1
    a.research(e,tmp_path,refresh=True)
    assert len(calls)==2


def test_title_matching():
    assert a.title_matches('A near-contact binary','A near contact binary: observations')
    assert not a.title_matches('The first binary','The second binary')


def test_no_local_url():
    with pytest.raises(ValueError): a.public_url('https://127.0.0.1/test')
    with pytest.raises(ValueError): a.public_url('http://example.org/test')


def test_unknown_stops_paid_writing(tmp_path):
    e=evidence(); e['selection']['archive_type']='unrecognized'
    result=a.run(e,tmp_path,args(generate=True,educational_budget_usd=1),None)
    assert not result['completed_chapters']


def test_assembly_preserves_partial_book(tmp_path):
    p=a.v3.make_plan(evidence()); sub=tmp_path/p['chapters'][0]['id']; sub.mkdir()
    (sub/'chapter.md').write_text('Original chapter')
    status=a.assemble(tmp_path,p)
    assert len(status['completed_chapters'])==1 and not status['all_chapters_written']
    assert 'Original chapter' in (tmp_path/'partial_book.md').read_text()
