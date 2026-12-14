"""SIMBAD curriculum inheritance, not independent classification verification."""
from pathlib import Path
from datetime import datetime
import csv
import io
import json

CACHE = Path(__file__).resolve().parents[2] / 'data/processed/simbad_type_hierarchy.json'
URL = 'https://simbad.idia.ac.za/simbad/sim-tap/sync'
QUERY = 'SELECT otype, label, description, is_candidate, path FROM otypedef'

# Explicit specializations take precedence over parent classes.
EXTRA = {
    'hb*':'horizontal_branch', 'horbranch*':'horizontal_branch', 'rr*':'horizontal_branch',
    'rrlyr':'horizontal_branch', 'ev*':'evolved_star', 'rg*':'evolved_star',
    'rgb*':'evolved_star', 'ab*':'evolved_star', 'agb*':'evolved_star',
    'pa*':'evolved_star', 'post-agb*':'evolved_star', 'c*':'evolved_star',
    's*':'evolved_star', 'lp*':'evolved_star', 'mi*':'evolved_star',
    'sy*':'interacting_binary', 'xb*':'interacting_binary', 'lxb':'interacting_binary',
    'hxb':'interacting_binary', 'nov*':'interacting_binary', 'no*':'interacting_binary',
    'rscvn':'binary', 'el*':'binary', 'pulsar':'pulsar',
    'star':'star', 'evolvedstar':'evolved_star', 'galaxy':'galaxy',
    'globularcluster':'cluster', 'opencluster':'cluster', 'planetaryneb':'nebula',
    'cld':'nebula', 'moc':'nebula', 'rne':'nebula',
    'dne':'nebula', 'rneb':'nebula', 'dkneb':'nebula', 'rfneb':'nebula',
}
# Do not assign a physical class from an emission-only detection or candidate label.

def candidate(code):
    code=code.casefold()
    return '?' in code or 'candidate' in code

def register(modules, profiles):
    modules.update({
        'giant_evolution':('Evolution beyond the main sequence',[
            'hydrogen shell burning and red giant expansion',
            'electron degeneracy in evolved stellar cores',
            'helium ignition and the triple alpha reaction',
            'stellar winds and mass loss during giant evolution']),
        'horizontal_branch':('Horizontal branch and red clump physics',[
            'core helium burning and horizontal branch morphology',
            'envelope mass and metallicity effects on horizontal branch stars',
            'red clump stars and cluster colour magnitude diagrams',
            'distinguishing core helium burning from red giant branch evolution',
            'post horizontal branch evolutionary pathways']),
    })
    base=list(profiles['star'])
    profiles['evolved_star']=base+['giant_evolution']
    profiles['horizontal_branch']=base+['giant_evolution','horizontal_branch']


def read_taxonomy():
    try:
        obj=json.loads(CACHE.read_text(encoding='utf-8'))
        return obj['types'] if isinstance(obj.get('types'),dict) else {}
    except (OSError,ValueError,KeyError,AttributeError):
        return {}


def parse_taxonomy(text):
    rows=list(csv.DictReader(io.StringIO(text.lstrip('\ufeff'))))
    if not rows or not {'otype','label','description','is_candidate','path'}<=set(rows[0]):
        raise ValueError('SIMBAD type response has unexpected columns')
    out={}
    for row in rows:
        code=row['otype'].strip().casefold()
        if code:
            record={k:row[k].strip() for k in ('otype','label','description','is_candidate','path')}
            out[code]=record
            if record['label']: out.setdefault(record['label'].casefold(),record)
    if len(rows)<100 or '*' not in out or 'hb*' not in out:
        raise ValueError('Incomplete SIMBAD taxonomy')
    return out


def sync_taxonomy():
    from . import educational_engine_v3 as v3
    import requests
    response=requests.post(URL,data={'request':'doQuery','lang':'ADQL','format':'csv','query':QUERY},timeout=(8,25))
    response.raise_for_status()
    if len(response.content)>2_000_000: raise ValueError('Taxonomy exceeds size limit')
    out=parse_taxonomy(response.text)
    CACHE.parent.mkdir(parents=True,exist_ok=True)
    v3.write_json(CACHE,{'source':URL,'query':QUERY,'types':out})
    return out


def resolve(evidence, old_classify, taxonomy=None):
    from . import educational_engine_v3 as v3
    s=evidence.get('selection',{})
    code=str(s.get('archive_type') or s.get('archive_profile',{}).get('otype') or '').strip().casefold()
    taxonomy=read_taxonomy() if taxonomy is None else taxonomy
    row=taxonomy.get(code,{})
    if candidate(code) or str(row.get('is_candidate','')).casefold() in {'1','true','yes'}:
        return 'unknown'
    canonical=str(row.get('otype') or code).casefold()
    if canonical in EXTRA: return EXTRA[canonical]
    if canonical in v3.CODES:
        # Preserve existing binary research behavior and exact profile matches.
        if canonical==code and s.get("archive_type"): return old_classify(evidence)
        return v3.CODES[canonical]
    for ancestor in reversed(str(row.get('path','')).split('>')):
        ancestor=ancestor.strip().casefold()
        if ancestor==canonical or candidate(ancestor): continue
        profile=EXTRA.get(ancestor,v3.CODES.get(ancestor))
        if profile and profile!='unknown': return profile
    if code: return 'unknown'
    return old_classify(evidence)


def select_plan(evidence,folder,offline):
    from . import educational_engine_v3 as v3
    register(v3.MODULES,v3.PROFILES)
    if not offline and not read_taxonomy():
        try: sync_taxonomy()
        except (OSError,ValueError,RuntimeError) as exc:
            print('SIMBAD hierarchy unavailable; using local exact mappings:',type(exc).__name__,flush=True)
    path=folder/'plan.json'
    new=v3.make_plan(evidence)
    if not path.exists(): return new
    old=v3.load(path)
    if old['object']!=new['object']: raise ValueError('Plan object mismatch')
    if old['profile']==new['profile']:
        return old
    # Never silently invalidate paid text or prepared request fingerprints.
    if any(folder.rglob('chapter.md')) or any(folder.rglob('automatic_request.json')) or any(folder.rglob('generation_result.json')) or any(folder.rglob('evidence.json')):
        raise ValueError('Curriculum changed; existing chapter evidence or writing preserved. Review migration before generation.')
    backup=folder/('plan_before_hierarchy_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
    v3.write_json(backup,old)
    print('Curriculum upgraded:',old['profile'],'->',new['profile'],flush=True)
    return new
