"""Local gallery visibility and stable rarity assignments; never modifies science data."""
from __future__ import annotations
import json, sqlite3, os, uuid
from pathlib import Path

TIERS = {'rare':'Rare','epic':'Epic','mythic':'Mythic','cosmic':'Cosmic'}

def read(path, default=None):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError): return default

def atomic_json(path, data):
    temp=path.with_name('.'+path.name+'.'+uuid.uuid4().hex+'.tmp')
    try:
        temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        os.replace(temp,path)
    finally: temp.unlink(missing_ok=True)

def hidden_ids(root):
    data=read(root/'.hidden_cards.json',[])
    return {x for x in data if isinstance(x,str)} if isinstance(data,list) else set()

def tier(value):
    if isinstance(value,dict): value=value.get('rarity') or value.get('tier')
    if not isinstance(value,str): value=getattr(value,'value',None)
    return TIERS.get(value.strip().lower()) if isinstance(value,str) else None

def original_entity(run, evidence, selection):
    imported=evidence.get('imported') or {}
    if not isinstance(imported,dict): imported={}
    entity={'canonical_name':selection.get('main_id'),'object_type':selection.get('archive_type'),'ra_deg':selection.get('ra_deg'),'dec_deg':selection.get('dec_deg')}
    oid=imported.get('object_id') or selection.get('object_id')
    # Use the same database identity and original saved rarity when available.
    db=run.parents[2]/'data'/'cosmic_discovery.db'
    if not db.is_file() or not isinstance(oid,int): return entity,None
    try:
        with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as conn:
            conn.row_factory=sqlite3.Row
            row=conn.execute('SELECT * FROM astronomical_objects WHERE object_id=?',(oid,)).fetchone()
            if row: entity.update(dict(row))
            cols={r[1] for r in conn.execute('PRAGMA table_info(discoveries)')}
            if {'object_id','rarity'}<=cols:
                order=' ORDER BY discovery_id' if 'discovery_id' in cols else ''
                for r in conn.execute('SELECT rarity FROM discoveries WHERE object_id=?'+order,(oid,)):
                    if tier(r[0]): return entity,tier(r[0])
    except sqlite3.Error: pass
    return entity,None

def card_rarity(run,evidence,selection):
    path=run/'card_rarity.json'
    saved=read(path,{})
    if isinstance(saved,dict) and tier(saved.get('rarity')):
        return {'rarity':tier(saved['rarity']),'rarity_source':saved.get('rarity_source','saved')}
    entity,existing=original_entity(run,evidence,selection)
    value=tier(selection.get('rarity')) or tier(evidence.get('rarity')) or existing
    source='existing discovery'
    if not value:
        try:
            from .rarity_engine import determine_rarity
            value=tier(determine_rarity(entity))
        except (ImportError,ValueError,TypeError,KeyError,AttributeError): value=None
        source='original rarity engine'
    if not value:
        value='Rare'; source='provisional fallback; original rarity unavailable'
    result={'rarity':value,'rarity_source':source}
    # Store only real rarity assignments. An unavailable original rule can be retried later.
    if not source.startswith('provisional'):
        try: atomic_json(path,result)
        except OSError: pass
    return result
