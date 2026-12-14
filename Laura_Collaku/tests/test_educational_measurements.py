from types import SimpleNamespace
import pytest
from cosmic_discovery import educational_measurements as m
from cosmic_discovery import educational_automation as a


def sample(name='Example object'):
    e={'selection':{'main_id':name,'archive_type':'G','catalogue_aliases':['Example object','TIC 12345']},'publications':[{'source_id':'P1','publication':{'title':'A study of '+name,'doi':'10.1234/abc','abstract':'The distance is 12.4 ± 0.3 Mpc.'}},{'source_id':'P2','publication':{'title':'A population survey','abstract':'The median age is 8.2 Gyr.'}}]}
    papers={'P1':{'sha256':'examplehash','pages':[{'pdf_page':2,'text':'Table 1\nMass\n3.2 ± 0.4 M_sun\nThe radius is 1.7 R_sun.'}]}}
    return e,papers


def test_source_locator_and_exact_uncertainty():
    e,p=sample(); r=m.collect(e,p); c=next(x for x in r['candidates'] if x['numeric_text']=='3.2 ± 0.4'); assert c['locator']['pdf_page']==2 and c['source_sha256']=='examplehash'; assert c['status'].startswith('candidate_')


def test_survey_not_assigned_to_target():
    e,p=sample(); r=m.collect(e,p); assert all(x['target_link']=='association_not_established' for x in r['candidates'] if x['source_id']=='P2')


def test_abstract_provenance():
    e,p=sample(); assert any(x['locator'].get('kind')=='abstract' for x in m.collect(e,p)['candidates'])


def test_html_locator():
    e,p=sample(); p['P1']['pages']=[{'html_section':'Results','section_char_offset':0,'text':'The distance is 1.2 kpc.'}]; assert any(x['locator'].get('html_section')=='Results' and 'pdf_page' not in x['locator'] for x in m.collect(e,p)['candidates'])


def test_chapter_filters_source_ids():
    e,p=sample(); packet={'chapter':{'id':'identity','concepts':['mass']},'publications':[{'source_id':'P1'}]}; m.attach(m.collect(e,p),packet); assert packet['numerical_evidence_candidates']; assert all(c['source_id']=='P1' for c in packet['numerical_evidence_candidates'])


def test_no_invented_values():
    e,p=sample(); e['publications']=[]; assert m.collect(e,{})['candidates']==[]


@pytest.mark.parametrize('name,code,content',[('Example galaxy','G','Rotation velocity 231 km'),('Example pulsar','Psr','Period 3.2 ms'),('Example planet','Pl','Temperature 970 K'),('Example nebula','PN','Emission wavelength 656.3 nm'),('Unknown object','???','Distance 18.2 pc')])
def test_multiple_object_classes(name,code,content):
    e,p=sample(name); e['selection']['archive_type']=code; p['P1']['pages']=[{'pdf_page':3,'text':content}]; assert any(x['locator'].get('pdf_page')==3 for x in m.collect(e,p)['candidates'])


def test_automatic_offline_inventory(tmp_path):
    e,p=sample(); e['publications']=[]; args=SimpleNamespace(generate=False,educational_budget_usd=None,chapter_tokens=8000,educational_offline=True,educational_refresh_papers=False,educational_max_new_chapters=None); a.run(e,tmp_path,args,None); assert (tmp_path/'educational_v3/numerical_evidence_candidates.json').exists()
