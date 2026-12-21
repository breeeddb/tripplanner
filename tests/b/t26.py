import os
import sys,json
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8813);B='http://127.0.0.1:8813/';errs=[];O=os.environ.get('OUT','out')+'/'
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
    h.click('#setBtn');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-17');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas|Lena'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(600)
    h.click('#shareBtn');h.wait_for_timeout(1200);url=h.input_value('#shareUrl');h.click('#sNo')
    j=crew(b,url,'Jonas');print('crew meal tab visible (off)',j.is_visible('#mealTab'))
    h.click('[data-tab="meals"]');h.wait_for_timeout(300);print('days',h.locator('.mday').count())
    h.check('[data-mset="mealsOn"]');h.wait_for_timeout(300);h.check('[data-mset="cookOn"]');h.wait_for_timeout(300)
    # host plans day1 dinner
    h.locator('[data-medit="2027-08-14|d"]').click();h.wait_for_timeout(200)
    h.fill('#mdDish','Köttbullar mit Kartoffeln');h.click('[data-mh="Fleisch"]');h.fill('#mdPrice','7,50');h.fill('#mdIng','Köttbullar 1 kg\nKartoffeln 2 kg\nPreiselbeeren');h.click('#mdOk');h.wait_for_timeout(500)
    h.locator('[data-medit="2027-08-15|l"]').click();h.click('[data-mk="out"]');h.fill('#mdDish','Fischbude am Hafen');h.fill('#mdPrice','18');h.click('#mdOk');h.wait_for_timeout(500)
    j.wait_for_timeout(1200);print('crew tab now',j.is_visible('#mealTab'));j.click('[data-tab="meals"]');j.wait_for_timeout(300)
    # Jonas: diet veg + suggestion
    j.locator('[data-diet]').first.click();j.click('[data-dt="veg"]');j.fill('#dtNote','Allergie: Sellerie');j.click('#dietForm .ok');j.wait_for_timeout(500)
    print('warn',j.locator('.mwarn').first.inner_text())
    j.locator('[data-msug="2027-08-16|d"]').click();j.fill('#mdDish','Gemüsecurry');j.fill('#mdPrice','5');j.fill('#mdIng','Reis\nKokosmilch\nCurrypaste');j.click('#mdOk');j.wait_for_timeout(600)
    j.locator('[data-mcook]').first.click();j.wait_for_timeout(500)
    l=crew(b,url,'Lena');l.click('[data-tab="meals"]');l.wait_for_timeout(500);l.locator('.msug [data-vv="1"]').first.click();l.wait_for_timeout(500)
    h.wait_for_timeout(1000);print('host sugs',[x.inner_text().replace('\n',' | ')[:120] for x in h.locator('.msug').all()],'tab count',h.inner_text('#mealCount'))
    print('cook',h.locator('.mcook').first.inner_text().replace('\n',' '))
    h.locator('[data-macc]').first.click();h.wait_for_timeout(600)
    print('meals db',sorted((v['day'],v['slot'],v.get('sug'),v.get('dish'),v.get('from'),v.get('cook')) for k,v in DB.items() if '/meals/' in k))
    print('diet db',[v for k,v in DB.items() if '/people/diet_' in k])
    h.set_viewport_size({'width':1280,'height':1400});h.locator('#vMeals').screenshot(path=O+'meal_host.png')
    j.wait_for_timeout(800);j.locator('[data-mv="shop"]').click();j.wait_for_timeout(300)
    print('shop groups',[x.inner_text().split('\n')[0] for x in j.locator('.shh').all()],'items',j.locator('.shi').count(),'count',j.inner_text('#shopCount'))
    j.locator('.shi input').first.check();j.wait_for_timeout(400);j.locator('[data-topack]').nth(2).click();j.wait_for_timeout(500)
    print('pack has',[v['text'] for k,v in DB.items() if '/pack/' in k and v['text']=='Preiselbeeren'])
    j.locator('#vMeals').screenshot(path=O+'meal_shop.png')
    j.locator('[data-mv="plan"]').click();j.wait_for_timeout(300);j.locator('#vMeals').screenshot(path=O+'meal_crew.png')
    h.wait_for_timeout(800);h.click('[data-tab="route"]');h.wait_for_timeout(300);print('route costs',h.locator('#tl .costs').inner_text().replace('\n',' | ') if h.locator('#tl .costs').count() else 'none')
    print('tabs fit mobile', j.evaluate("(()=>{const t=document.getElementById('tabs');return [t.scrollWidth,t.clientWidth]})()"))
    j.locator('#tabs').screenshot(path=O+'meal_tabs.png')
    b.close()
print(errs);srv.shutdown()
