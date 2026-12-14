from cosmic_discovery import educational_engine_v3 as v3
from cosmic_discovery import educational_hierarchy as h


def ev(code):
    return {'selection':{'main_id':'Example','archive_type':code},'publications':[]}


def test_horizontal_branch():
    p=v3.make_plan(ev('HB*'))
    assert p['profile']=='horizontal_branch'
    ids=[c['id'] for c in p['chapters']]
    assert ids.index('stellar_nuclear')<ids.index('horizontal_branch')
    assert 'helium ignition and the triple alpha reaction' in v3.MODULES['giant_evolution'][1]


def test_inheritance():
    rows={'newtype':{'otype':'newtype','path':'* > Ev* > newtype','is_candidate':'0'}}
    assert h.resolve(ev('newtype'),lambda e:'unknown',rows)=='evolved_star'


def test_galaxy_inheritance():
    rows={'newtype':{'otype':'newtype','path':'G > newtype','is_candidate':'0'}}
    assert h.resolve(ev('newtype'),lambda e:'unknown',rows)=='galaxy'


def test_candidate():
    rows={'newtype':{'otype':'newtype','path':'* > newtype','is_candidate':'1'}}
    assert h.resolve(ev('newtype'),lambda e:'star',rows)=='unknown'
    assert v3.make_plan(ev('HB?'))['profile']=='unknown'


def test_specialization():
    assert v3.make_plan(ev('PN'))['profile']=='nebula'
    assert v3.make_plan(ev('EB*'))['profile']=='binary'
    assert v3.make_plan(ev('Psr'))['profile']=='pulsar'


def test_saved_unknown_plan(tmp_path):
    v3.write_json(tmp_path/'plan.json',v3.make_plan(ev('HB*'),'unknown'))
    plan=h.select_plan(ev('HB*'),tmp_path,True)
    assert plan['profile']=='horizontal_branch'
    assert list(tmp_path.glob('plan_before_hierarchy_*.json'))


def test_paid_preserved(tmp_path):
    import pytest
    v3.write_json(tmp_path/'plan.json',v3.make_plan(ev('HB*'),'unknown'))
    (tmp_path/'chapter.md').write_text('existing')
    with pytest.raises(ValueError,match='preserved'):
        h.select_plan(ev('HB*'),tmp_path,True)
    assert (tmp_path/'chapter.md').read_text()=='existing'


def test_unknown_stays_unknown():
    assert v3.make_plan(ev('unmapped_zzzzz'))['profile']=='unknown'
