import json
from cosmic_discovery import web_app as w, web_rarity as r

def make(root, name, rarity=None):
    path=root/name; path.mkdir(parents=True)
    selection={'main_id':name,'archive_type':'EB*'}
    if rarity: selection['rarity']=rarity
    (path/'evidence.json').write_text(json.dumps({'selection':selection}))
    return path

def test_hidden_only_applies_to_old_cards(tmp_path):
    root=tmp_path/'results/autonomous_discovery'
    old=make(root,'old','Epic'); make(root,'comprehensive_discovery_001','Rare')
    (root/'.hidden_cards.json').write_text('["old"]')
    make(root,'summon_new','Cosmic')
    assert {x['id'] for x in w.collection(root)}=={'comprehensive_discovery_001','summon_new'}
    assert (old/'evidence.json').exists()

def test_tiers_persist(tmp_path):
    root=tmp_path/'results/autonomous_discovery'
    for t in r.TIERS.values():
        p=make(root,t,t)
        result=w.discovery_info(p)
        assert result['rarity']==t
        assert json.loads((p/'card_rarity.json').read_text())['rarity']==t
        (p/'evidence.json').write_text(json.dumps({'selection':{'main_id':t,'rarity':'Rare'}}))
        assert w.discovery_info(p)['rarity']==t

def test_unknown_is_explicit(tmp_path,monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,'cosmic_discovery.rarity_engine',None)
    p=make(tmp_path/'results/autonomous_discovery','unknown')
    result=w.discovery_info(p)
    assert result['rarity']=='Rare' and result['rarity_source'].startswith('provisional')
    assert not (p/'card_rarity.json').exists()

def test_original_engine(tmp_path,monkeypatch):
    import sys,types
    fake=types.ModuleType('cosmic_discovery.rarity_engine')
    fake.determine_rarity=lambda entity: 'Mythic' if entity['object_type']=='EB*' else None
    monkeypatch.setitem(sys.modules,'cosmic_discovery.rarity_engine',fake)
    p=make(tmp_path/'results/autonomous_discovery','test')
    assert w.discovery_info(p)['rarity']=='Mythic'

def test_original_assets():
    assert 'id="reveal"' in (w.ASSETS/'index.html').read_text()
    js=(w.ASSETS/'app.js').read_text(); css=(w.ASSETS/'style.css').read_text()
    assert "s.mode==='research'" in js and 'showModal()' in js
    for t in r.TIERS: assert '.tier-'+t in css
    assert 'prefers-reduced-motion' in css
