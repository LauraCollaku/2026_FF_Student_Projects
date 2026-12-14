import pytest
from cosmic_discovery import educational_engine_v3 as v3
from cosmic_discovery import educational_quality as q
from cosmic_discovery import educational_automation as a

@pytest.mark.parametrize('profile',list(v3.PROFILES))
def test_all_profiles(profile):
    p=v3.make_plan({'selection':{'main_id':'Example object'}},profile)
    r=q.screen_plan(p)
    assert r['seed_curriculum_checks_passed'] and not r['scientifically_verified']
    assert r['classification_review_required']==(profile=='unknown')

def test_missing_concept():
    p=v3.make_plan({'selection':{'main_id':'Example object'}},'star')
    c=next(c for c in p['chapters'] if c['id']=='stellar_nuclear')
    c['concepts'].remove('CNO cycle')
    with pytest.raises(ValueError,match='Missing required curriculum concepts'): q.screen_plan(p)

def test_missing_application():
    p=v3.make_plan({'selection':{'main_id':'Example object'}},'galaxy')
    p['chapters'][1]['object_application']=''
    with pytest.raises(ValueError,match='Missing object application'): q.screen_plan(p)

def packet():
    return {'chapter':{'id':'gravity','role':'theory_and_application','concepts':['orbital motion','angular momentum']},'identity':{'selection':{'main_id':'V* RU UMi'}},'previous_chapters':[]}

def test_generic_draft_flagged():
    r=q.screen_chapter('### RU UMi\nGeneric discussion of orbital motion. [A0]',packet(),{})
    assert not r['quality_screen']['target_alias_in_prose']
    assert 'Missing explicit object application subsection.' in r['editorial_flags']

def test_grounded_structure_not_verification():
    text='### Applying the science to this discovery\nRU UMi has orbital motion inferred from eclipses. [A0]\n### Scientific uncertainties\nThe period is not measured here.'
    r=q.screen_chapter(text,packet(),{})
    assert not r['editorial_flags']
    assert not r['educational_quality_verified']

def test_missing_citation():
    r=q.screen_chapter('### Applying the science to this discovery\nRU UMi shows orbital motion.\n### Scientific uncertainties\nUnknown.',packet(),{})
    assert any('no archive' in f for f in r['editorial_flags'])

def test_repeat_and_worked_example():
    p=packet(); p['previous_chapters']=[{'equation_signatures':['P^2=4\\pi^2a^3/(GM)']}]
    r=q.screen_chapter(r'\[P^2=4\pi^2a^3/(GM)\]',p,{})
    assert r['quality_screen']['repeated_equation_count']==1
    assert any('worked example' in f for f in r['editorial_flags'])

def test_offline_runner_report(tmp_path):
    from types import SimpleNamespace
    args=SimpleNamespace(generate=False,educational_offline=True,educational_refresh_papers=False)
    a.run({'selection':{'main_id':'Example star','archive_type':'*'},'publications':[]},tmp_path,args,None)
    assert (tmp_path/'educational_v3/curriculum_quality.json').exists()
