import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from cosmic_discovery import educational_engine_v3 as v3


def ev(code, title=None):
    p=[] if not title else [{'source_id':'P1','publication':{'title':title,'abstract':'Example abstract','doi':'10.0000/example'},'pdf_excerpts':[]}]
    return {'selection':{'main_id':'V* RU UMi','archive_type':code},'publications':p,'scientific_context':{'entity':{'object_type':'Unclassified'}}}

@pytest.mark.parametrize('code,profile,topic', [('EB*','binary','binary'),('AL*','interacting_binary','roche'),('*','star','stellar_nuclear'),('BH','black_hole','black_hole'),('NS','neutron_star','neutron'),('Psr','pulsar','pulsar'),('WD*','white_dwarf','white_dwarf'),('G','galaxy','galaxy'),('QSO','agn','accretion'),('Pl','planet','planet'),('PN','nebula','nebula'),('SNR','supernova_remnant','remnant'),('GlC','cluster','cluster'),('Ast','small_body','small_body'),('new_code','unknown','unknown'),('BH?','unknown','unknown')])
def test_adaptive_curriculum(code,profile,topic):
    plan=v3.make_plan(ev(code)); assert plan['profile']==profile
    assert topic in {x['id'] for x in plan['chapters']}
    assert plan['classification_verified'] is False
    v3.validate_plan(plan)


def test_ru_umi():
    plan=v3.make_plan(ev('EB*','The near-contact binary RU Ursae Minoris'))
    ids=[c['id'] for c in plan['chapters']]
    assert plan['profile']=='interacting_binary'
    assert ids.index('gravity')<ids.index('roche')
    assert ids.index('stellar_structure')<ids.index('roche')
    assert 'stellar_nuclear' in ids
    assert 'Roche potential and Lagrange points' in next(c['concepts'] for c in plan['chapters'] if c['id']=='roche')


def test_duplicate_concept():
    plan=v3.make_plan(ev('EB*')); plan['chapters'][1]['concepts'].append(plan['chapters'][0]['concepts'][0])
    with pytest.raises(ValueError,match='Duplicate concept'): v3.validate_plan(plan)


def test_missing_required_domain():
    plan=v3.make_plan(ev('G')); plan['chapters']=[c for c in plan['chapters'] if c['id']!='galaxy']
    for c in plan['chapters']: c['prerequisites']=[x for x in c['prerequisites'] if x!='galaxy']
    with pytest.raises(ValueError,match='Missing seed'): v3.validate_plan(plan)


def test_citation_and_editor_flags():
    text='Example concept. '*200+'[A0]\n### Key ideas\n'+'supplied evidence. '*4
    packet={'textbooks':[{'source_id':'T1001'}],'publications':[]}
    review=v3.check_chapter(text,packet)
    assert len(review['editorial_flags'])==2
    assert not review['scientifically_verified']
    with pytest.raises(ValueError): v3.check_chapter(text+'[P999]',packet)


def test_offline_packet_without_textbooks(tmp_path):
    evidence=ev('EB*'); plan=v3.make_plan(evidence)
    engine=SimpleNamespace(comprehensive_textbooks=lambda *args: ([],{}),comprehensive_identity=lambda e:e['selection'])
    packet=v3.build_packet(engine,evidence,plan,0,tmp_path,{})
    assert packet['textbooks']==[]
    assert packet['research_limitations']['full_text_search_automated'] is False
    assert packet['chapter']['id']=='identity'


def test_prior_draft_context(tmp_path):
    evidence=ev('EB*'); plan=v3.make_plan(evidence)
    (tmp_path/'identity').mkdir(); (tmp_path/'identity'/'chapter.md').write_text('### Physical introduction\nA short explanation.\n\\[F=ma\\]')
    engine=SimpleNamespace(comprehensive_textbooks=lambda *args: ([],{}),comprehensive_identity=lambda e:e['selection'])
    packet=v3.build_packet(engine,evidence,plan,1,tmp_path,{})
    assert packet['previous_chapters'][0]['headings']==['### Physical introduction']
    assert packet['previous_chapters'][0]['equation_signatures']==['F=ma']


def test_local_paper_pages_ranked():
    pages=[{'pdf_page':1,'text':'Background'},{'pdf_page':2,'text':'Roche potential Table 2 radius'}]
    assert v3.rank_pages(pages,['Roche potential'])[0]['pdf_page']==2
