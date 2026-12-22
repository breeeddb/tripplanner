import os,sys
sys.path.insert(0,'.')
# Packliste: Filter liegen hinter dem Filter-Knopf, der aktive Filter steht als Chip daneben
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8849);B='http://127.0.0.1:8849/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for w,hh,mob,cs in [(390,844,True,'light'),(390,844,True,'dark'),(320,640,True,'light'),(1366,800,False,'dark')]:
        for k in list(S.DB):S.DB.pop(k)
        h=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:200]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700);print(w,cs)
        X=lambda c:h.evaluate('c=>X(c)',c)
        X("P.pack=cleanTrip({pack:[['Jacke','Kleidung'],['Socken','Kleidung'],['Zelt','Ausrüstung'],['Kocher','Ausrüstung'],['Pass','Dokumente'],['Schlafsack','Übernachtung'],['Powerbank','Elektronik'],['Seife','Hygiene & Gesundheit'],['Gewürze','Gemeinsam']].map((a,i)=>({id:'k'+i,text:a[0],cat:a[1],whos:i==2?[]:['Robin']}))}).pack;render()")
        h.click('[data-tab=pack]');h.wait_for_timeout(500)
        zu=lambda:h.evaluate("document.querySelector('#pFBox').offsetHeight")==0 and h.get_attribute('#pFBtn','aria-expanded')=='false'
        # Teilen-Fenster und Schalter im Zurücksetzen-Fenster
        h.click('#shareBtn');h.wait_for_timeout(700);g=h.evaluate("(()=>{const b=document.querySelector('#shareDlg .box'),r=b.getBoundingClientRect(),v=e=>e.offsetParent!==null;return{breit:b.scrollWidth<=b.clientWidth,im:r.left>=0&&r.right<=innerWidth,oben:r.top>=0,knoepfe:[...b.querySelectorAll('button,a,label.shr')].filter(v).map(e=>e.innerText.split('\\n')[0].trim()),einfuegen:v(document.querySelector('#pasteIn'))}})()");ok('Teilen-Fenster',g['breit'] and g['im'] and g['oben'] and not g['einfuegen'] and g['knoepfe']==['','Kopieren','Per WhatsApp senden','Datei speichern','Datei laden','Neuen Link erzeugen'],g)
        ok('WhatsApp-Link enthält den Trip-Link','wa.me' in h.get_attribute('#waBtn','href') and 'trip%3Dlofoten' in h.get_attribute('#waBtn','href'));h.locator('#shareDlg .box').screenshot(path=O+f'teilen_{w}_{cs}.png')
        h.click('#newKey');h.wait_for_timeout(300);z=h.locator('#kyChk').bounding_box();ok('Schalter hat die richtige Form',round(z['width'])==44 and round(z['height'])==26,z);h.check('#kyChk');ok('Schalter geht an',h.is_checked('#kyChk'));h.click('#kyNo');h.click('#sNo');h.wait_for_timeout(200)
        ok('Filter am Anfang verborgen',zu() and h.locator('.pfact').count()==0)
        shot=lambda n:h.locator('#vPack').screenshot(path=O+f'{n}_{w}_{cs}.png')
        shot('f1_zu');h.click('#pFBtn');h.wait_for_timeout(500);g=h.evaluate("[document.querySelector('#pFBox').offsetHeight,document.documentElement.scrollWidth-innerWidth]");ok('Knopf klappt auf',g[0]>60 and g[1]<=0,g);shot('f2_auf')
        h.click('#pFil [data-pf="Hygiene & Gesundheit"]');h.wait_for_timeout(900);ok('nach der Wahl zu, Chip da',zu() and 'Hygiene' in h.inner_text('.pfact'),h.inner_text('.pfact').replace('\n',' '))
        ok('nur die Kategorie in der Liste','Seife' in h.inner_text('#pList') and 'Zelt' not in h.inner_text('#pList'));shot('f3_aktiv')
        r=h.locator('.pfact').bounding_box();f=h.locator('#pFBtn').bounding_box();ok('Chip neben dem Knopf, im Bild',r['x']+r['width']<=w and abs(r['y']-f['y'])<2,r)
        h.click('.pfact');h.wait_for_timeout(500);ok('Chip antippen: alles wieder da',X('pFilter')=='all' and h.locator('.pfact').count()==0)
        h.click('#pFBtn');h.wait_for_timeout(400);h.locator('#pFil button').first.focus();h.keyboard.press('Escape');h.wait_for_timeout(500);ok('Escape klappt zu',zu())
        X("P.pack=[];render()");h.wait_for_timeout(200);ok('leere Liste ohne Filterknopf',not h.is_visible('#pFBtn'))
        h.context.close()
    b.close()
print(bad);srv.shutdown()
