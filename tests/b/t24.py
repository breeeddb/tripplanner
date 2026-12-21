import os
import sys,json
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8811);B='http://127.0.0.1:8811/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
PL={'münchen':('München Hbf',48.1402,11.5586),'nürnberg':('Nürnberg Hbf',49.4456,11.0825),'köln':('Köln Hbf',50.9430,6.9589),'berlin':('Berlin Hbf',52.5251,13.3694)}
def photon(r):
    from urllib.parse import urlparse,parse_qs
    q=parse_qs(urlparse(r.request.url).query).get('q',[''])[0].lower()
    f=[{'type':'Feature','properties':{'name':v[0],'osm_value':'station','country':'Deutschland'},'geometry':{'type':'Point','coordinates':[v[2],v[1]]}} for k,v in PL.items() if k.startswith(q[:4])]
    r.fulfill(status=200,content_type='application/json',body=json.dumps({'features':f}))
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]));pg.on('dialog',lambda d:d.accept())
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'photon.komoot.io/api' in u:return photon(r)
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
def login(pg,m,pw):pg.fill('#liMail',m);pg.fill('#liPw',pw);pg.click('#liOk');pg.wait_for_timeout(1500)
def crew(b,url,name,vw=390):
    f=b.new_context(viewport={'width':vw,'height':860},device_scale_factor=2).new_page();setup(f,'C-'+name);f.goto(url);f.wait_for_timeout(1800)
    f.locator('#nNames button',has_text=name).click();f.wait_for_timeout(300);f.click('#avNo');f.wait_for_timeout(400);return f
def addst(pg,q):
    pg.fill('#brQ',q);pg.wait_for_timeout(700);pg.locator('#brRes [data-bhit]').first.click();pg.wait_for_timeout(200)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900},device_scale_factor=2).new_page();setup(h,'H')
    h.goto(B+'host.html');h.wait_for_timeout(1200);login(h,'schmuel@example.com','geheim')
    h.click('[data-upload]');h.wait_for_timeout(800);h.click('.trip');h.wait_for_timeout(1500)
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas|Lena'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(600)
    h.click('[data-tab="route"]');h.wait_for_timeout(300)
    print('off box:',h.inner_text('#brBox').replace('\n',' | ')[:120])
    h.check('#brOn');h.wait_for_timeout(500);print('meta splitOn',[v.get('splitOn') for k,v in DB.items() if k.count('/')==1])
    # host adds an Abreise for Lena from last stop to Köln
    h.click('[data-bnew="out"]');h.wait_for_timeout(300)
    h.locator('#brWho button',has_text='Lena').click();addst(h,'Köln')
    opts=h.locator('#brAt option').all_inner_texts();print('at options',opts[:3],'...')
    h.select_option('#brAt',index=3);h.wait_for_timeout(200)
    h.locator('#brDlg .box').screenshot(path=O+'br_dlg_host.png')
    h.click('#brOk');h.wait_for_timeout(600)
    print('host cards',[x.inner_text().replace('\n',' | ')[:140] for x in h.locator('.bcard').all()])
    h.click('#shareBtn');h.wait_for_timeout(400);url=h.input_value('#shareUrl');h.click('#sNo')
    # crew Jonas proposes Anreise from München via Nürnberg meeting at stop 1
    j=crew(b,url,'Jonas');j.click('[data-tab="route"]');j.wait_for_timeout(300)
    print('crew box',j.inner_text('#brBox').replace('\n',' | ')[:220])
    j.click('[data-bnew="in"]');j.wait_for_timeout(300);addst(j,'München');addst(j,'Nürnberg')
    j.locator('[data-bmode]').first.select_option('bus')
    j.locator('#brDlg .box').screenshot(path=O+'br_dlg_crew.png')
    j.click('#brOk');j.wait_for_timeout(800)
    print('crew cards',[x.inner_text().replace('\n',' | ')[:160] for x in j.locator('.bcard').all()])
    print('db branch stops',sorted((v['name'],v.get('sug'),v.get('bk'),v.get('bo'),v.get('mode')) for k,v in DB.items() if '/stops/' in k and v.get('br')))
    h.wait_for_timeout(800);print('host sees',[x.inner_text().replace('\n',' | ')[:160] for x in h.locator('.bcard').all()])
    h.locator('[data-bacc]').first.click();h.wait_for_timeout(600)
    print('after accept sug flags',sorted((v['name'],v.get('sug')) for k,v in DB.items() if '/stops/' in k and v.get('br')))
    print('route count',h.inner_text('#kStops'),'sug count',h.inner_text('#kSug'))
    h.locator('#brBox').screenshot(path=O+'br_box_host.png')
    h.screenshot(path=O+'br_map_host.png')
    h.locator('[data-bfoc="Lena"]').click();h.wait_for_timeout(1200);h.screenshot(path=O+'br_map_lena.png')
    j.wait_for_timeout(800);j.locator('#brBox').screenshot(path=O+'br_box_crew.png')
    print('jonas can edit accepted?',j.locator('.bcard [data-bred]').count())
    # toggle off hides
    h.uncheck('#brOn');h.wait_for_timeout(800);j.wait_for_timeout(800);print('crew after off',repr(j.inner_text('#brBox')),'| pins bp',j.locator('.pin.bp').count())
    b.close()
print(errs);srv.shutdown()
