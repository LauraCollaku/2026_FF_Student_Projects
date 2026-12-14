"""Local Cosmic Discovery interface. Run from the repository root."""
from __future__ import annotations
import argparse, html, json, os, re, secrets, signal, subprocess, sys, threading, uuid
from collections import deque
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from markdown_it import MarkdownIt
from .web_rarity import hidden_ids, card_rarity

ASSETS=Path(__file__).with_name('web_assets')
ID=re.compile(r'[A-Za-z0-9_-]{1,100}\Z')
MD=MarkdownIt('commonmark',{'html':False,'linkify':False}).enable('table').disable(['link','image','autolink'])
MATH=re.compile(r'\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)')

def read_json(p, default=None):
    try: return json.loads(p.read_text(encoding='utf-8'))
    except (OSError,ValueError): return default

def clean_name(s):
    return re.sub(r'^V\*\s+', '', str(s or 'Unidentified object'))

def md_html(text):
    # Preserve TeX delimiters through Markdown; never trust generated raw HTML.
    prefix='CDMATH'+uuid.uuid4().hex+'X'; parts={}
    def save(m):
        key=prefix+str(len(parts))+'END'; parts[key]=html.escape(m.group(),quote=True); return key
    result=MD.render(MATH.sub(save,text))
    for key,value in parts.items(): result=result.replace(key,value)
    return result

def safe_run(root,rid):
    if not isinstance(rid,str) or not ID.fullmatch(rid): raise ValueError('Invalid discovery ID')
    p=root/rid
    if p.is_symlink() or p.resolve().parent!=root.resolve(): raise ValueError('Invalid discovery path')
    return p

def discovery_info(p):
    e=read_json(p/'evidence.json',{}) or {}; s=e.get('selection',{}) or {}
    if not s: return None
    a=s.get('archive_profile') or e.get('imported',{}).get('archive_profile') or {}
    plan=read_json(p/'educational_v3'/'plan.json',{}) or {}
    chapters=plan.get('chapters',[])
    done=sum((p/'educational_v3'/c['id']/'chapter.md').is_file() for c in chapters if ID.fullmatch(str(c.get('id',''))))
    old=len(list((p/'comprehensive').glob('chapter_*/chapter.md')))
    return {**card_rarity(p,e,s),'id':p.name,'name':clean_name(s.get('main_id')),'type':s.get('archive_type') or a.get('otype') or 'Unclassified', 'profile':plan.get('profile','unclassified'), 'ra':s.get('ra_deg'),'dec':s.get('dec_deg'),'references':s.get('reference_count'),'parallax':a.get('plx_value'),'completed':done,'planned':len(chapters),'legacy':old,'concepts':sum(len(c.get('concepts',[])) for c in chapters),'research':read_json(p/'educational_v3'/'automatic_research_inventory.json',[]) or []}

def collection(root):
    if not root.exists(): return []
    out=[]; hidden=hidden_ids(root)
    for p in sorted(root.iterdir(),key=lambda x:x.name,reverse=True):
        if p.name not in hidden and p.is_dir() and not p.is_symlink() and ID.fullmatch(p.name):
            info=discovery_info(p)
            if info: out.append(info)
    return out

def book(root,rid,edition):
    p=safe_run(root,rid); info=discovery_info(p)
    if not info: raise ValueError('Discovery not found')
    if edition not in ('v3','legacy'): raise ValueError('Unknown edition')
    result=[]
    if edition=='v3':
        folder=p/'educational_v3'; plan=read_json(folder/'plan.json',{}) or {}
        for c in plan.get('chapters',[]):
            cid=c.get('id','')
            if not ID.fullmatch(cid): continue
            result.append((c.get('title',cid),folder/cid/'chapter.md',c.get('concepts',[])))
    else:
        for f in sorted((p/'comprehensive').glob('chapter_*/chapter.md')):
            packet=read_json(f.parent/'evidence.json',{}) or {}
            result.append((packet.get('chapter',{}).get('title',f.parent.name.replace('_',' ').title()),f,[]))
    pages=[]; toc=[]
    for title,path,concepts in result:
        start=len(pages); toc.append({'title':title,'page':start,'written':path.is_file()})
        if not path.is_file():
            pages.append({'chapter':title,'heading':'Planned chapter','html':'<p>This chapter has not been generated. Its learning objectives are:</p><ul>'+''.join('<li>'+html.escape(str(c))+'</li>' for c in concepts)+'</ul>'}); continue
        text=path.read_text(encoding='utf-8')
        # Split only at Markdown headings; keep equations and tables intact.
        sections=re.split(r'(?m)(?=^#{2,3}\s+)',text)
        for section in sections:
            if not section.strip(): continue
            heading=re.match(r'^#{2,3}\s+(.+)',section)
            pages.append({'chapter':title,'heading':heading.group(1) if heading else title,'html':md_html(section)})
        if len(pages)==start: pages.append({'chapter':title,'heading':title,'html':'<p>Empty draft.</p>'})
    return {'info':info,'edition':edition,'pages':pages,'toc':toc}

class Jobs:
    def __init__(self,repo):
        self.repo=repo; self.lock=threading.RLock(); self.process=None; self.state={'status':'idle','run':None,'mode':None,'logs':[]}; self.logs=deque(maxlen=150)
    def snapshot(self):
        with self.lock: return dict(self.state,logs=list(self.logs))
    def start(self,rid=None,budget=None,confirm=False):
        with self.lock:
            if self.process is not None: raise ValueError('A discovery is already running')
            root=self.repo/'results/autonomous_discovery'
            if rid is None:
                if budget is not None: raise ValueError('Research the new object first')
                rid='summon_'+uuid.uuid4().hex[:12]
            else:
                p=safe_run(root,rid)
                if not discovery_info(p): raise ValueError('Discovery not found')
            cmd=[sys.executable,'-u','-m','cosmic_discovery.autonomous_discovery','--run',rid,'--educational']
            if budget is not None:
                if confirm is not True or isinstance(budget,bool) or not isinstance(budget,(float,int)) or not 0<budget<=5: raise ValueError('Confirm a total writing allowance between $0 and $5')
                if not (safe_run(root,rid)/'educational_v3'/'plan.json').is_file(): raise ValueError('Research plan required before writing')
                cmd+=['--generate','--educational-offline','--educational-budget-usd',str(budget),'--chapter-tokens','8000']
            env=dict(os.environ,PYTHONPATH=str(self.repo/'src'),PYTHONUNBUFFERED='1')
            self.logs.clear(); self.state={'status':'running','run':rid,'mode':'writing' if budget is not None else 'research','returncode':None}
            try:
                proc=subprocess.Popen(cmd,cwd=self.repo,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,text=True,errors='replace',start_new_session=True)
            except OSError:
                self.state['status']='failed'; raise
            self.process=proc
            threading.Thread(target=self._collect,args=(proc,),daemon=True).start()
            return rid
    def _collect(self,proc):
        assert proc.stdout is not None
        for line in proc.stdout:
            # Never include obvious credentials in browser output.
            if 'OPENAI_API_KEY' in line or re.search(r'\bsk-[A-Za-z0-9_-]{12,}',line): line='[Credential-related diagnostic omitted]'
            with self.lock: self.logs.append(line.rstrip()[:700])
        code=proc.wait()
        with self.lock:
            stopping=self.state['status']=='stopping'; self.state.update(status='stopped' if stopping else 'finished' if code==0 else 'failed',returncode=code); self.process=None
    def stop(self):
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                self.state['status']='stopping'; self.process.send_signal(signal.SIGINT)

def make_server(repo,port=8765):
    repo=Path(repo).resolve(); root=repo/'results/autonomous_discovery'; token=secrets.token_urlsafe(32); jobs=Jobs(repo)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def send(self,data,content='application/json; charset=utf-8',status=200):
            if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
            self.send_response(status); self.send_header('Content-Type',content); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; font-src 'self' https://cdn.jsdelivr.net data:; img-src 'self' data: https://alasky.cds.unistra.fr; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"); self.end_headers(); self.wfile.write(data)
        def allowed_host(self): return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
        def do_GET(self):
            if not self.allowed_host(): return self.send({'error':'Local access only'},status=403)
            u=urlsplit(self.path); q=parse_qs(u.query)
            try:
                if u.path=='/': return self.send((ASSETS/'index.html').read_text().replace('__LOCAL_TOKEN__',token).encode(),'text/html; charset=utf-8')
                if u.path in ('/app.js','/style.css'): return self.send((ASSETS/u.path[1:]).read_bytes(),'application/javascript; charset=utf-8' if u.path.endswith('.js') else 'text/css; charset=utf-8')
                if u.path=='/api/collection': return self.send(collection(root))
                if u.path=='/api/status': return self.send(jobs.snapshot())
                if u.path=='/api/book': return self.send(book(root,q.get('id',[''])[0],q.get('edition',['v3'])[0]))
                return self.send({'error':'Not found'},status=404)
            except (ValueError,OSError,KeyError,TypeError) as e: return self.send({'error':str(e)},status=400)
        def do_POST(self):
            if not self.allowed_host() or not secrets.compare_digest(self.headers.get('X-Local-Token',''),token): return self.send({'error':'Unauthorized'},status=403)
            origin=self.headers.get('Origin')
            if origin and origin not in (f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'): return self.send({'error':'Unauthorized origin'},status=403)
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<=n<=4096: raise ValueError('Invalid request size')
                data=json.loads(self.rfile.read(n) or b'{}')
                if not isinstance(data,dict): raise ValueError('Invalid request')
                if self.path=='/api/summon': return self.send({'run':jobs.start()})
                if self.path=='/api/write':
                    if data.get('budget') is None or not data.get('run'): raise ValueError('Budget and discovery required')
                    return self.send({'run':jobs.start(data['run'],data['budget'],data.get('confirm'))})
                if self.path=='/api/stop': jobs.stop(); return self.send({'ok':True})
                return self.send({'error':'Not found'},status=404)
            except (ValueError,OSError,KeyError,TypeError) as e: return self.send({'error':str(e)},status=400)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler); server.jobs=jobs; return server

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--port',type=int,default=8765); args=p.parse_args(); repo=Path.cwd()
    if not (repo/'src/cosmic_discovery/educational_automation.py').is_file(): p.error('Run from Cosmic Discovery project after installing automation')
    server=make_server(repo,args.port); print(f'Cosmic Discovery: http://127.0.0.1:{server.server_port}',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.jobs.stop(); server.server_close()
if __name__=='__main__': main()
