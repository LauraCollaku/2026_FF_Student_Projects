import json, threading, urllib.request, urllib.error
import pytest
from cosmic_discovery import web_app as w

def fixture(tmp_path):
    root=tmp_path/'results/autonomous_discovery'; run=root/'example'; old=run/'comprehensive/chapter_001'; old.mkdir(parents=True)
    (run/'evidence.json').write_text(json.dumps({'selection':{'main_id':'V* RU UMi','archive_type':'EB*','reference_count':96}}))
    (old/'evidence.json').write_text(json.dumps({'chapter':{'title':'Roche geometry'}}))
    (old/'chapter.md').write_text('Intro.\n\n### Formula\n\n\\[x^2\\]\n\n<script>alert(1)</script>')
    folder=run/'educational_v3'; folder.mkdir(); (folder/'plan.json').write_text(json.dumps({'profile':'binary','chapters':[{'id':'identity','title':'Meet RU UMi','concepts':['Physical nature']}]}))
    return root

def test_collection(tmp_path):
    items=w.collection(fixture(tmp_path)); assert len(items)==1 and items[0]['name']=='RU UMi' and items[0]['legacy']==1 and items[0]['planned']==1

def test_legacy_pages(tmp_path):
    result=w.book(fixture(tmp_path),'example','legacy'); assert len(result['pages'])==2 and '\\[x^2\\]' in result['pages'][1]['html'] and '<script>' not in result['pages'][1]['html']

def test_plan_preview(tmp_path):
    result=w.book(fixture(tmp_path),'example','v3'); assert not result['toc'][0]['written'] and 'Physical nature' in result['pages'][0]['html']

@pytest.mark.parametrize('bad',['../example','/tmp','a/b','..',''])
def test_path_safety(tmp_path,bad):
    with pytest.raises(ValueError): w.safe_run(fixture(tmp_path),bad)

def test_paid_authorization(tmp_path):
    fixture(tmp_path); jobs=w.Jobs(tmp_path)
    for budget,confirm in [(2,False),(6,True),(True,True),(float('nan'),True)]:
        with pytest.raises(ValueError): jobs.start('example',budget,confirm)

def test_local_http(tmp_path):
    fixture(tmp_path); server=w.make_server(tmp_path,0); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start(); base=f'http://127.0.0.1:{server.server_port}'
    try:
        assert json.load(urllib.request.urlopen(base+'/api/collection'))[0]['id']=='example'
        req=urllib.request.Request(base+'/api/summon',data=b'{}',method='POST')
        with pytest.raises(urllib.error.HTTPError) as exc: urllib.request.urlopen(req)
        assert exc.value.code==403
        assert b'COSMIC DISCOVERY' in urllib.request.urlopen(base+'/').read()
    finally: server.shutdown(); server.server_close(); thread.join()
