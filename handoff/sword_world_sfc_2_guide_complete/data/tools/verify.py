"""Validate the generated files and exercise the packaged previews in Chromium."""
from settings import *
from guide_content import CHAPTERS, DECISIONS
from zipfile import ZipFile
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from urllib.parse import urlsplit,unquote
from threading import Thread
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from PIL import Image
import hashlib,json,os,re
W=R/'analysis/sw2guide'
def readj(path):return json.loads(path.read_text('utf8'))
m=readj(OUT/'bundle.json');assert m['format']=='gt-bundle/1'
for v in m['media']:assert (OUT/v['path']).is_dir()
for v in [m['patch']['file'],m['post']['html'],m['guides_hub']['card']]+[x['html'] for x in m['pages']]:assert (OUT/v).is_file(),v
for img in [m['post']['featured']['file'],m['post']['seo']['og_image']]+[x['seo']['og_image'] for x in m['pages']]:
    p=next((root/img for root in (P/'media',G/'og') if (root/img).is_file()))
    assert Image.open(p).size==(1200,630)
with ZipFile(OUT/m['patch']['file']) as z:
    assert set(z.namelist())=={BPS,'README.txt'} and z.testzip() is None
    assert hashlib.sha1(z.read(BPS)).hexdigest()=='e54b404bad9aa0788a09b60143bd69b74e36b44f'
inv=readj(D/'inventory.json');assert inv['published_text']+inv['preserved']==5881
ids={line.split(' ',1)[0] for p in (D/'script').glob('part*.md') for line in p.read_text('utf8').splitlines() if line and not line.startswith('#')}
assert len(ids)==inv['published_text']
for refs in [c[-1] for c in CHAPTERS]+[c[-1] for c in DECISIONS.values()]:assert set(refs.split())<=ids
pp=BeautifulSoup((P/'post.html').read_text('utf8'),'html.parser')
assert len(pp.select('#gt-release'))==1 and len(pp.select('.shots img'))==6
for el in pp.select('.shots img'):assert Image.open(P/'media'/Path(el['src']).name).size==(512,448)
targets={url(k):G/f for k,f,_,_,_ in PAGES}|{PATCH:P/'post.html'}
for p in [G/f for _,f,*_ in PAGES]+[P/'post.html',G/'hub-card.html']:
    s=BeautifulSoup(p.read_text('utf8'),'html.parser')
    for a in s.select('a[href]'):
        u=urlsplit(a['href'])
        if u.path.startswith(('/guides/sword-world','/translations/sword-world')):assert u.path in targets
pages=sorted((G/'preview').glob('*.html')); assert len(pages)==7
for p in pages:
    s=BeautifulSoup(p.read_text('utf8'),'html.parser')
    for el in s.select('a[href],img[src]'):
        ref=el.get('href',el.get('src'));u=urlsplit(ref)
        if u.scheme or u.netloc:continue
        dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        assert dest.is_file(),(p.name,ref)
        if u.fragment:assert BeautifulSoup(dest.read_bytes(),'html.parser').find(id=unquote(u.fragment)),(dest,u.fragment)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(R)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)+'/'
def address(p):return base+p.relative_to(R).as_posix()
checks=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width in [1100,375]:
        ctx=browser.new_context(viewport=dict(width=width,height=900),device_scale_factor=1)
        ctx.route('**/*',lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        for p in pages:
            page.goto(address(p),wait_until='networkidle')
            page.evaluate("Promise.all([document.fonts.ready,...Array.from(document.images,i=>{i.loading='eager';return i.decode()})])")
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,p.name,page.evaluate('document.documentElement.scrollWidth'))
            assert page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.complete&&x.naturalWidth>0)')
            if p.name in ('1-hub.html','2-complete-walkthrough.html','patch.html','0-guides.html'):page.screenshot(path=str(W/f'{width}-{p.stem}.png'))
            page.locator('details').evaluate_all('(xs)=>xs.forEach(d=>d.open=true)')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,p.name,'details')
            if p.name=='patch.html':
                assert page.locator('#gt-release').evaluate("(e)=>getComputedStyle(e).getPropertyValue('--ink').trim()")=='#16233a'
            if p.name=='4-battle.html':
                page.locator('#og-q').fill('Requiem');page.wait_for_selector('.og-hit:visible')
            if p.name=='2-complete-walkthrough.html':
                assert page.locator('.og-ch').count()==27
                check=page.locator('input[data-id=decision-16]');check.check()
                assert page.locator('#og-progtxt').inner_text().startswith('1 /')
                page.reload();assert check.is_checked()
                q=page.locator('#og-q');q.fill('Earthcleaver');q.press('Enter')
                assert re.match(r'1 / [1-9]',page.locator('#og-count').inner_text())
                page.locator('#og-next').click();assert page.locator('#og-count').inner_text().startswith('2 /')
                q.fill('');q.press('Enter');page.locator('a[href="#chapter-27"]').first.click();assert page.url.endswith('#chapter-27')
            if p.name=='3-missables.html':
                assert page.locator('input[data-id=decision-16]').is_checked()
            checks.append(dict(width=width,page=p.name))
        page.goto(address(W/'live-card-preview.html'),wait_until='networkidle')
        old=BeautifulSoup(Path(sys.argv[3]).read_bytes(),'html.parser').select('.gth-card')
        assert page.locator('.gth-card').count()==1+len(old)
        page.locator('#gth-q').fill(GAME);card=page.locator('.gth-card[data-title="Sword World SFC 2"]');card.wait_for(state='visible');page.locator('#gth-q').press('Enter')
        assert page.locator('.gth-card:visible').count()==1
        assert card.locator('.gth-go').get_attribute('href')==url('walkthrough')
        assert not errors,errors
        ctx.close()
    browser.close()
server.shutdown()
res=dict(preview_checks=checks,current_hub_before=len(old),current_hub_after=len(old)+1,search_reload_cross_page='PASS',static_links='PASS',manifest_patch_hash='PASS',version='v0.23')
(D/'web_validation.json').write_text(json.dumps(res,indent=2),'utf8');print(json.dumps(res))
