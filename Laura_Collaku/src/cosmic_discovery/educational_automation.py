"""One-command educational discovery orchestration. Sources and drafts remain private.
No paid generation without --generate and a separate explicit total allowance.
"""
from __future__ import annotations
import hashlib
import ipaddress
import json
import math
from pathlib import Path
import re
import socket
from urllib.parse import quote, urljoin, urlsplit
from html.parser import HTMLParser

from . import educational_engine_v3 as v3
from . import educational_measurements as measurements  # NUMERICAL_EVIDENCE_V1
from . import educational_quality as quality  # EDUCATIONAL_QUALITY_V1
from . import educational_theory_library as theory  # REUSABLE_THEORY_LIBRARY_V1

VERSION = 1
MAX_PDF = 15 * 1024 * 1024


def _words(text):
    return re.findall(r'[^\W_]+', str(text).casefold(), re.UNICODE)


def title_matches(expected, actual):
    a, b = _words(expected), _words(actual)
    if not a or not b:
        return False
    return ''.join(a) in ''.join(b)


def public_url(url):
    """Reject non-HTTPS, credentialed URLs, non-public hosts and ports."""
    u = urlsplit(url)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.port not in (None, 443):
        raise ValueError('Unsafe or unsupported URL')
    addresses = socket.getaddrinfo(u.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError('Non-public destination')
    return url


def fetch(url, limit, accept='*/*'):
    import requests
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(5):
            public_url(url)
            with session.get(url, headers={'User-Agent':'CosmicDiscovery/1.0 ScientificResearch', 'Accept':accept}, timeout=(10, 25), stream=True, allow_redirects=False) as response:
                if response.status_code in (301,302,303,307,308):
                    url = urljoin(url, response.headers['Location'])
                    continue
                response.raise_for_status()
                data=bytearray()
                for chunk in response.iter_content(65536):
                    data.extend(chunk)
                    if len(data)>limit:
                        raise ValueError('Download size limit exceeded')
                return bytes(data), url
    raise ValueError('Too many redirects')


class PDFLink(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('name','').casefold()=='citation_pdf_url' and a.get('content'):
            self.links.append(a['content'])


def parse_pdf(data, expected_title, url, doi, method):
    import pymupdf
    if not data.startswith(b'%PDF-'):
        raise ValueError('Not a PDF')
    with pymupdf.open(stream=data,filetype='pdf') as doc:
        if not 0<len(doc)<=100 or doc.needs_pass:
            raise ValueError('Unsupported PDF length or encrypted PDF')
        pages=[]; remaining=300000
        for i,page in enumerate(doc):
            t=page.get_text('text',sort=True).strip()
            if t and remaining:
                t=t[:remaining]; remaining-=len(t)
                pages.append({'pdf_page':i+1,'text':t})
        first=' '.join(x['text'] for x in pages if x['pdf_page']<=2)
        metadata_title=(doc.metadata or {}).get('title','')
        if not (title_matches(expected_title,first) or title_matches(expected_title,metadata_title)):
            raise ValueError('PDF title could not be matched')
        if len(first)<100: raise ValueError('No usable first-page text')
        return {'title':expected_title,'doi':doi,'sha256':hashlib.sha256(data).hexdigest(),
                'association':'automatic_title_match_not_independent_scientific_verification',
                'url':url,'retrieval_method':method,'page_count':len(doc),'text_truncated':remaining==0,'pages':pages}


def _acquire_v1(record):
    pub=record['publication']; title=pub.get('title') or ''; doi=pub.get('doi') or ''
    if not title: return None, ['missing title']
    errors=[]; candidates=[]
    arxiv=pub.get('versioned_arxiv_id') or ''
    if re.fullmatch(r'(?:\d{4}\.\d{4,5}|[A-Za-z.-]+/\d{7})(?:v\d+)?',arxiv):
        candidates.append(('https://arxiv.org/pdf/'+arxiv,'archive_matched_arxiv'))
    # Crossref metadata links are leads, not proof of open access. No login,
    # authentication or paywall circumvention; a denied or inaccessible URL is skipped.
    if re.fullmatch(r'10\.\d{4,9}/\S+',doi):
        try:
            raw,_=fetch('https://api.crossref.org/works/'+quote(doi,safe='/'),2*1024*1024,'application/json')
            m=json.loads(raw)['message']
            if m.get('DOI','').casefold()!=doi.casefold() or not any(title_matches(title,t) for t in m.get('title',[])):
                raise ValueError('Crossref identity mismatch')
            for link in m.get('link',[]):
                if link.get('content-type','').lower()=='application/pdf' and link.get('URL'):
                    candidates.append((link['URL'],'crossref_pdf_link'))
            if m.get('URL'):
                candidates.append((m['URL'],'doi_landing_page'))
        except Exception as exc:
            errors.append('crossref: '+type(exc).__name__)
    seen=set()
    for url,method in candidates[:4]:
        if url in seen: continue
        seen.add(url)
        try:
            data,resolved=fetch(url,MAX_PDF if method!='doi_landing_page' else 2*1024*1024,'application/pdf,text/html;q=0.8')
            if data.startswith(b'%PDF-'):
                return parse_pdf(data,title,resolved,doi,method),errors
            if method=='doi_landing_page':
                parser=PDFLink(); parser.feed(data.decode('utf-8',errors='replace'))
                for link in parser.links[:2]:
                    try:
                        pdf,pdf_url=fetch(urljoin(resolved,link),MAX_PDF,'application/pdf')
                        return parse_pdf(pdf,title,pdf_url,doi,'publisher_pdf_metadata'),errors
                    except Exception as exc: errors.append('publisher PDF: '+type(exc).__name__)
        except Exception as exc:
            errors.append(method+': '+type(exc).__name__)
    return None, errors or ['no accessible matched PDF link']


# EDUCATIONAL_RESEARCH_FALLBACK_V2

def _clean_title(s):
    # SIMBAD sometimes wraps journal titles in {\em ...} or \textit{...}.
    s = re.sub(r'\\(?:emph|em|textit|textbf|rm|it|bf)\b', '', str(s))
    return ''.join(_words(s))


def title_matches(expected, actual):
    a, b = _clean_title(expected), _clean_title(actual)
    return bool(a and b and a in b)


def _doi_matches(a, b):
    from urllib.parse import unquote
    def clean(x):
        x = unquote(str(x or '')).strip().casefold()
        return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', x)
    return bool(clean(a) and clean(a) == clean(b))


def parse_article_html(data, title, doi, url, method):
    # Conservative extraction: a landing page or abstract alone is not full text.
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(data, 'html.parser')
    def metas(name):
        return [m.get('content', '') for m in soup.find_all('meta')
                if str(m.get('name', '')).casefold() == name]
    if not any(title_matches(title, t) for t in metas('citation_title')):
        raise ValueError('HTML citation title mismatch')
    if not any(_doi_matches(doi, d) for d in metas('citation_doi')):
        raise ValueError('HTML citation DOI missing or mismatched')
    selectors = ('#article-body', '.article-body', '.article__body',
                 '#article_body', '[itemprop="articleBody"]', 'article',
                 'div.article', '#article')
    for selector in selectors:
        for body in soup.select(selector)[:4]:
            # Select real article content and preserve table cells in readable order.
            for tag in body.select('script, style, nav, aside, footer, form, .references, .ref-list, .bibliography'):
                tag.decompose()
            sections=[]; heading='Article body'; parts=[]
            def flush():
                if parts:
                    sections.append({'html_section': heading, 'text':'\n'.join(parts)})
                    parts.clear()
            for el in body.find_all(['h2','h3','h4','p','table']):
                if el.find_parent('table') is not None: continue
                if el.name.startswith('h'):
                    flush(); heading=el.get_text(' ', strip=True)
                    if re.match(r'^\s*(?:\d+[.\s]+)?(?:references|bibliography|acknowledg)',heading,re.I): break
                elif el.name=='table':
                    rows=[' | '.join(c.get_text(' ',strip=True) for c in r.find_all(['td','th'])) for r in el.find_all('tr')]
                    if rows: parts.append('\n'.join(rows))
                else:
                    t=el.get_text(' ', strip=True)
                    if t: parts.append(t)
            flush()
            names=' '.join(s['html_section'] for s in sections)
            total=sum(len(s['text']) for s in sections)
            if total < 3000 or not re.search(r'\bintroduction\b',names,re.I) or not re.search(r'\b(conclusions?|summary|results|discussion)\b',names,re.I):
                continue
            remaining=300000; chunks=[]
            for s in sections:
                # Small chunks let the V3 packet select passages without losing a long section.
                for pos in range(0,len(s['text']),6000):
                    if remaining<=0: break
                    t=s['text'][pos:pos+min(6000,remaining)]; remaining-=len(t)
                    chunks.append({'html_section':s['html_section'],'section_char_offset':pos,'text':t})
            return {'title':title,'doi':doi,'sha256':hashlib.sha256(data).hexdigest(),
                    'association':'HTML_citation_title_and_DOI_match_not_independent_scientific_verification',
                    'url':url,'retrieval_method':method,'format':'html','text_truncated':remaining==0,'pages':chunks}
    raise ValueError('No sufficiently complete article body detected')


def acquire(record):
    # Preserve the existing successful path before trying additional public sources.
    paper, errors = _acquire_v1(record)
    if paper: return paper, errors
    pub=record['publication']; title=pub.get('title') or ''; doi=pub.get('doi') or ''
    if not title or not re.fullmatch(r'10\.\d{4,9}/\S+',doi): return None, errors
    seen=set()
    def attempt(url,method):
        if not url or url in seen: return None
        seen.add(url)
        try:
            data,resolved=fetch(url,MAX_PDF,'application/pdf,text/html;q=0.8')
            if data.startswith(b'%PDF-'):
                return parse_pdf(data,title,resolved,doi,method)
            parser=PDFLink(); parser.feed(data.decode('utf-8',errors='replace'))
            for link in parser.links[:2]:
                try:
                    pdf,pdf_url=fetch(urljoin(resolved,link),MAX_PDF,'application/pdf')
                    return parse_pdf(pdf,title,pdf_url,doi,method+'_pdf_metadata')
                except Exception as exc:
                    errors.append(method+'_pdf_metadata: '+type(exc).__name__)
            return parse_article_html(data,title,doi,resolved,method+'_html')
        except Exception as exc:
            errors.append(method+': '+type(exc).__name__)
            return None
    # Crossref can contain a legacy HTTP URL or an unusable landing URL.
    paper=attempt('https://doi.org/'+quote(doi,safe='/:()'),'direct_https_doi')
    if paper: return paper,errors
    # Exact DOI lookup: do not accept title-only search hits as the same work.
    try:
        url='https://api.semanticscholar.org/graph/v1/paper/DOI:'+quote(doi,safe='/:()')+'?fields=title,externalIds,openAccessPdf'
        raw,_=fetch(url,2*1024*1024,'application/json')
        m=json.loads(raw)
        if not _doi_matches(doi,(m.get('externalIds') or {}).get('DOI')) or not title_matches(title,m.get('title','')):
            raise ValueError('Semantic Scholar identity mismatch')
        paper=attempt((m.get('openAccessPdf') or {}).get('url'),'semantic_scholar_oa')
        if paper: return paper,errors
    except Exception as exc: errors.append('semantic_scholar: '+type(exc).__name__)
    return None,errors



def research(evidence, folder, offline=False, refresh=False):
    cache=folder/'research'; cache.mkdir(exist_ok=True)
    papers={}; inventory=[]
    # The existing discovery runner already ranks its selected bibliography.
    for rec in evidence.get('publications',[]):
        sid=rec['source_id']
        if not re.fullmatch(r'P\d+',sid): raise ValueError('Invalid source ID')
        pub=rec['publication']; identity=v3.digest({'title':pub.get('title'),'doi':pub.get('doi'),'arxiv':pub.get('versioned_arxiv_id')})
        path=cache/(sid+'.json'); saved=v3.load(path) if path.exists() else None
        if saved and saved.get('identity')!=identity: saved=None
        if not offline and (saved is None or (refresh and not saved.get('paper'))):
            paper,errors=acquire(rec)
            saved={'identity':identity,'paper':paper,'errors':errors}
            v3.write_json(path,saved)
        paper=saved.get('paper') if saved else None
        if paper: papers[sid]=paper
        item={'source_id':sid,'title':pub.get('title'),'doi':pub.get('doi'),
              'status':('matched_html_text' if paper.get('format')=='html' else 'matched_pdf_text') if paper else 'abstract_or_metadata_only',
              'errors':saved.get('errors',[]) if saved else ['offline; not attempted']}
        if paper:
            item.update(url=paper['url'],sha256=paper['sha256'])
            item['html_chunks' if paper.get('format')=='html' else 'pdf_pages']=len(paper['pages'])
        inventory.append(item)
        print('Research',sid,item['status'],flush=True)
    v3.write_json(folder/'automatic_research_inventory.json',inventory)
    return papers


def total_cap(folder, engine, dollars):
    if dollars is None or not math.isfinite(dollars) or not 0<dollars<=5:
        raise ValueError('Explicit --educational-budget-usd >0 and <=5 required')
    path=folder/'automation_budget.json'
    saved=v3.load(path) if path.exists() else {'baseline_microusd':engine.get_spending_summary()['committed_cost_microusd']}
    cap=saved['baseline_microusd']+int(dollars*1_000_000)
    saved.update(total_allowance_usd=dollars,absolute_ledger_cap_microusd=cap)
    v3.write_json(path,saved)
    return cap


def assemble(folder,plan):
    sections=[]; ids=[]; flags={}
    for c in plan['chapters']:
        sub=folder/c['id']; p=sub/'chapter.md'
        if p.exists():
            ids.append(c['id']); sections.append('## '+c['title']+'\n\n'+p.read_text(encoding='utf-8'))
            if (sub/'review.json').exists(): flags[c['id']]=v3.load(sub/'review.json').get('editorial_flags',[])
    if sections:
        content='# '+plan['object']+' — educational draft\n\n'+ '\n\n'.join(sections)
        tmp=folder/'partial_book.md.tmp'; tmp.write_text(content,encoding='utf-8'); tmp.replace(folder/'partial_book.md')
    status={'object':plan['object'],'completed_chapters':ids,'planned_chapters':len(plan['chapters']),
            'all_chapters_written':len(ids)==len(plan['chapters']),'editorial_flags':flags,
            'scientifically_verified':False,'educational_quality_verified':False}
    v3.write_json(folder/'automation_status.json',status)
    return status


def run(evidence,directory,args,engine):
    folder=directory/'educational_v3'; folder.mkdir(exist_ok=True)
    plan_path=folder/'plan.json'
    from . import educational_hierarchy as hierarchy  # SIMBAD_HIERARCHY_V1
    plan=hierarchy.select_plan(evidence,folder,args.educational_offline)
    v3.write_json(folder/"curriculum_quality.json",quality.screen_plan(plan))
    if plan['object']!=evidence['selection']['main_id']: raise ValueError('Plan object mismatch')
    v3.write_json(plan_path,plan)
    v3.write_json(folder/'source_inventory.json',v3.source_inventory(evidence))
    for i,c in enumerate(plan['chapters'],1): print(f'{i:02d}. {c["title"]}',flush=True)
    if args.generate and (args.educational_budget_usd is None or not math.isfinite(args.educational_budget_usd) or not 0<args.educational_budget_usd<=5):
        raise ValueError('Explicit --educational-budget-usd >0 and <=5 required')
    if args.generate and not 1000<=args.chapter_tokens<=18000: raise ValueError('Use 1000–18000 chapter tokens')
    papers=research(evidence,folder,args.educational_offline,args.educational_refresh_papers)
    measurement_ledger=measurements.collect(evidence,papers)
    v3.write_json(folder/"numerical_evidence_candidates.json",measurement_ledger)
    print("Numerical evidence candidates:",len(measurement_ledger["candidates"]),"(unverified)",flush=True)
    v3.write_json(folder/"theory_library_inventory.json",theory.inventory(plan))
    status=assemble(folder,plan)
    if not args.generate:
        print('Automatic plan and research saved; no OpenAI requests.',flush=True); return status
    if plan['profile']=='unknown':
        print('Unresolved curriculum classification. Research saved; paid writing deferred.',flush=True); return status
    if status['all_chapters_written']: print('All existing chapters preserved.'); return status
    from dotenv import load_dotenv
    from .ai_budget import BudgetExceededError
    load_dotenv(Path.cwd()/'.env',override=False)
    cap=total_cap(folder,engine,args.educational_budget_usd)
    provider=engine.create_live_openai_provider(allow_live=True)
    written=0
    try:
        for i,c in enumerate(plan['chapters']):
            sub=folder/c['id']; sub.mkdir(exist_ok=True)
            if (sub/'chapter.md').exists(): continue
            if args.educational_max_new_chapters is not None and written>=args.educational_max_new_chapters: break
            path=sub/'evidence.json'; request_path=sub/'automatic_request.json'
            # Reuse exact prepared inputs after interruption to preserve cache identity.
            if request_path.exists():
                packet=v3.load(path); request=v3.load(request_path)
                if packet.get('plan_sha256')!=v3.digest(plan): raise ValueError('Saved request belongs to a different plan')
            else:
                packet=v3.build_packet(engine,evidence,plan,i,folder,papers)
                measurements.attach(measurement_ledger,packet)
                packet['plan_sha256']=v3.digest(plan)
                packet['research_limitations']['full_text_search_automated']=not args.educational_offline
                author=v3.AUTHOR+'\nA matched PDF or article HTML is source evidence, not independent review. Prioritize actual reported parameters and explain model assumptions. Cite PDF page numbers for PDFs and named HTML sections for HTML; never invent page numbers. Do not copy source prose.'
                author += "\nFollow the numerical_evidence_policy. Candidate excerpts are unverified research leads, not a fact table. Include relevant supported real quantities with context and calculate physical consequences where justified. Never assign survey values or ambiguous table cells to the discovered object."
                author += quality.AUTHOR_ADDENDUM
                author += "\n" + theory.AUTHOR_ADDENDUM
                theory.attach(packet)
                request=engine.comprehensive_request(author,packet,args.chapter_tokens)
                v3.write_json(path,packet); v3.write_json(request_path,request)
            try:
                text,result=engine.comprehensive_paid(request,provider,cap)
            except BudgetExceededError:
                print('Total discovery allowance reached; completed chapters preserved.',flush=True); break
            v3.write_json(sub/'generation_result.json',result)
            text=theory.combine(text,packet)
            review=quality.screen_chapter(text,packet,v3.check_chapter(text,packet)); v3.write_json(sub/'review.json',review)
            tmp=sub/'chapter.md.tmp'; tmp.write_text(text,encoding='utf-8'); tmp.replace(sub/'chapter.md')
            if not packet.get('reusable_theory'):
                try:
                    theory.harvest(text,packet)
                except OSError as exc:
                    print('Theory draft storage unavailable:',type(exc).__name__,flush=True)
            v3.write_json(folder/'theory_library_inventory.json',theory.inventory(plan))
            written+=1; status=assemble(folder,plan)
            print('Saved',c['id'],'| words:',len(text.split()),'| flags:',review['editorial_flags'],flush=True)
    finally: provider.close()
    return assemble(folder,plan)
