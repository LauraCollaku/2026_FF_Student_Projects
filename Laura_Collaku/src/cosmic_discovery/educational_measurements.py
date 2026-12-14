"""Offline collection of numerical evidence leads, not verified measurements."""
from __future__ import annotations
import json
import re
import unicodedata
from . import educational_engine_v3 as v3

NUMBER = r'(?<![\w.])[+−–-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*(?:[eE][+−-]?\d+|[×x]\s*10\s*\^?\s*[+−-]?\d+))?'
UNCERTAINTY = re.compile(NUMBER+r'\s*(?:±|\+\s*/\s*-|\+/-)\s*'+NUMBER)
# Intentionally broad physical units; this is retrieval, not interpretation.
UNIT = re.compile(NUMBER+r'\s*(?:%|°|″|′|\b(?:mas|arcsec|arcmin|pc|kpc|Mpc|Gpc|au|AU|ly|nm|μm|µm|mm|cm|km|m|K|keV|MeV|GeV|eV|Hz|kHz|MHz|GHz|s|ms|yr|Myr|Gyr|day[s]?|hour[s]?|mag|kg|erg|Jy|mJy|W|Pa|tesla|gauss|dex|M☉|R☉|L☉|M⊙|R⊙|L⊙|M_sun|R_sun|L_sun|solar\s+masses|solar\s+radii|solar\s+luminosities)\b)', re.I)
LABEL = re.compile(r'\b(?:mass(?:es)?|radi(?:us|i)|temperature|period|inclination|eccentricity|luminosity|velocity|redshift|distance|parallax|density|pressure|abundance|metallicity|flux|magnitude|gravity|field strength|frequency|energy|age|rate|wavelength|diameter|separation|depth|width|composition|rotation|dispersion|acceleration|optical depth|scale height|spectral index|amplitude)\b',re.I)
DECIMAL = re.compile(r'(?<![\w.])\d+\.\d+(?![\w.])')
WORDS = re.compile(r'[^\W_]+',re.UNICODE)
STOP = {'the','a','an','of','and','in','to','for','with','on','where','applicable','from','object','actual','available','scientific','data','physical','general'}
MAX_PER_SOURCE=150


def normalized(text):
    return ' '.join(WORDS.findall(unicodedata.normalize('NFKC',str(text)).casefold()))


def aliases(evidence):
    sel=evidence.get('selection',{})
    names=[sel.get('main_id',''),*(sel.get('catalogue_aliases') or [])]
    result=set()
    for name in names:
        if not isinstance(name,str): continue
        n=normalized(re.sub(r'^V\*\s*','',name,flags=re.I))
        if len(n)>=5 and not n.isdigit(): result.add(n)
    return sorted(result)


def mentions(text,names):
    n=' '+normalized(text)+' '
    return any(' '+a+' ' in n for a in names)


def candidates_for_passage(text, locator, sid, title, doi, names, paper_hash=None):
    # Keep the original excerpt and exact match, no conversion of units, no guessed
    # component assignments or reconstruction of scrambled PDF tables.
    lines=str(text or '').splitlines()
    direct=mentions(title,names)
    for i,line in enumerate(lines):
        if not line.strip(): continue
        # Search short windows so a split PDF table label/number is not discarded.
        local='\n'.join(lines[max(0,i-2):i+3])
        if len(local)>2200: local=local[:2200]
        if len(line)>12000: line=line[:12000]
        matches=list(UNCERTAINTY.finditer(line))+list(UNIT.finditer(line))
        if not matches and LABEL.search(local): matches=list(DECIMAL.finditer(line))
        if not matches and '|' in line and len(re.findall(NUMBER,line))>=2:
            matches=list(re.finditer(NUMBER,line))
        if not matches: continue
        # Include the neighboring table heading or sentence. Keep exact numeric strings.
        for m in sorted(matches,key=lambda m:(m.start(),-len(m.group()))):
            if any(m.start()>=x.start() and m.end()<=x.end() and len(x.group())>len(m.group()) for x in matches): continue
            if len(line)>550:
                excerpt=line[max(0,m.start()-220):m.end()+220]
            else: excerpt=local[:1600]
            relation='target_alias_in_excerpt' if mentions(excerpt,names) else 'target_alias_in_title' if direct else 'association_not_established'
            yield {'source_id':sid,'title':title,'doi':doi,'locator':dict(locator,extracted_line=i+1),
                   'numeric_text':m.group().strip(),'excerpt':excerpt,'target_link':relation,
                   'status':'candidate_requires_context_and_unit_verification', 'source_sha256':paper_hash,
                   'explicit_uncertainty':bool(UNCERTAINTY.search(m.group()))}


def collect(evidence,papers):
    names=aliases(evidence); results=[]; seen=set(); summaries=[]
    for record in evidence.get('publications',[]):
        sid=record['source_id']; pub=record['publication']; title=pub.get('title') or ''; doi=pub.get('doi')
        paper=papers.get(sid) or {}; passages=[]
        for page in paper.get('pages',[]):
            locator={k:page[k] for k in ('pdf_page','html_section','section_char_offset') if k in page}
            if locator: passages.append((page.get('text',''),locator,paper.get('sha256')))
        if pub.get('abstract'): passages.append((pub['abstract'],{'kind':'abstract'},None))
        pool=[]; found=0
        for text,loc,h in passages:
            for item in candidates_for_passage(text,loc,sid,title,doi,names,h):
                key=(sid,json.dumps(loc,sort_keys=True),item['numeric_text'],item['excerpt'])
                if key in seen: continue
                seen.add(key); found+=1; pool.append(item)
        # Prefer locally identified targets and explicit uncertainties over generic numbers.
        rank={'target_alias_in_excerpt':2,'target_alias_in_title':1,'association_not_established':0}
        pool.sort(key=lambda c:(rank[c['target_link']],c['explicit_uncertainty']),reverse=True)
        chosen=pool[:MAX_PER_SOURCE]; results.extend(chosen)
        summaries.append({'source_id':sid,'candidates_detected':found,'candidates_retained':len(chosen),'full_text_available':bool(paper)})
    return {'version':1,'object':evidence.get('selection',{}).get('main_id'), 'aliases_used':names,
            'status':'unverified_numeric_evidence_leads','scientifically_verified':False,
            'sources':summaries,'candidates':results}


def chapter_candidates(ledger,packet,limit=11000):
    # Never introduce an ID that the chapter citation validator cannot recognize.
    allowed={p['source_id'] for p in packet.get('publications',[])}
    query=' '.join(packet['chapter'].get('concepts',[])+packet['chapter'].get('theory_queries',[]))
    terms=set(normalized(query).split())-STOP
    chapter=packet['chapter']['id']
    def score(c):
        overlap=len(terms & set(normalized(c['excerpt']).split()))
        relation={'target_alias_in_excerpt':4,'target_alias_in_title':3,'association_not_established':0}[c['target_link']]
        return (3*overlap+relation+int(c['explicit_uncertainty']),relation,overlap)
    candidates=[c for c in ledger['candidates'] if c['source_id'] in allowed]
    candidates=[c for c in candidates if chapter in ('identity','observations','synthesis') or score(c)[2]>0]
    candidates.sort(key=score,reverse=True)
    # Diversify by source and avoid a single repeated passage filling the request.
    out=[]; used=set(); per={}
    for c in candidates:
        sid=c['source_id']; key=(sid,c['excerpt'])
        if key in used or per.get(sid,0)>=8: continue
        if len(json.dumps(out+[c],ensure_ascii=False).encode())>limit: continue
        out.append(c); used.add(key); per[sid]=per.get(sid,0)+1
    return out


def attach(ledger,packet):
    packet['numerical_evidence_candidates']=chapter_candidates(ledger,packet)
    packet['numerical_evidence_policy']='Unverified source excerpts. Determine whose quantity it is, its physical definition, units, uncertainty, component, epoch and model before using. Do not treat survey or theoretical numbers as target properties. Cite original source ID and actual page or section. If attribution is unclear, omit the number or label the uncertainty. Missing measurements do not prevent teaching theory.'
    # Existing packet size is bounded by V3; drop only added candidate records if needed.
    while len(json.dumps(packet,ensure_ascii=False).encode())>218000 and packet['numerical_evidence_candidates']:
        packet['numerical_evidence_candidates'].pop()
    return packet
