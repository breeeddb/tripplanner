import os
import sys,subprocess
sys.path.insert(0,'.')
from srv import start,DB
from playwright.sync_api import sync_playwright
srv=start(8812);B='http://127.0.0.1:8812/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg,tag):
    pg.on('pageerror',lambda e:errs.append(tag+' '+str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
N=int(sys.argv[1]) if len(sys.argv)>1 else 120
import random;random.seed(1)
words=['Zahnbürste','Regenjacke','Wanderschuhe','Powerbank 20.000 mAh','Ladekabel USB-C','Sonnencreme LSF 50','Mückenspray','Reisepass','Interrail-Pass','Badelatschen','Handtuch (Mikrofaser)','Stirnlampe','Taschenmesser','Erste-Hilfe-Set','Trinkflasche','Müsliriegel','Kartenspiel','Ohrenstöpsel','Schlafmaske','Wollsocken','Mütze','Handschuhe','Fleecepullover','Badehose','Kamera','Ersatzakku','Adapter Norwegen','Zelt','Isomatte','Schlafsack']
CATS=['Dokumente','Kleidung','Übernachtung','Ausrüstung','Elektronik','Hygiene & Gesundheit','Lebensmittel','Gemeinsam','Sonstiges']
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1280,'height':900}).new_page();setup(h,'H');h.evaluate("()=>0")
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    h.click('#newTrip');h.fill('#tName','Nordwärts zu den Lofoten');h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28');h.evaluate("X('TD.rows=[];'+JSON.stringify('Robin|Jonas|Lena'.split('|'))+'.forEach(tcAddName);tcDraw()')");h.click('#tOk');h.wait_for_timeout(800)
    tid=[k for k in DB if k.count('/')==1][0]
    import json,time
    for i in range(N):
        w=words[i%len(words)]+('' if i<len(words) else ' '+str(i//len(words)+1))
        whos=random.choice([[],['?'],['Robin'],['Jonas','Lena'],['~']])
        DB[tid+'/pack/k'+str(i)]={'id':'k'+str(i),'text':w,'cat':CATS[i%len(CATS)],'prio':i<6,'whos':whos,'qty':random.choice([1,1,1,2,3]),'cnt':{},'links':([{'u':'https://apps.apple.com/app/interrail-rail-planner/id1234567','n':'App iPhone'}] if i%17==0 else []),'by':'Schmül','byUid':'u','u':1}
    h.wait_for_timeout(1500);h.click('[data-tab="pack"]');h.evaluate("X(`['_',...PCATS].forEach(c=>POPEN.add(c));renderPack()`)");h.wait_for_timeout(500)
    print('items',h.locator('#pList li, #pPrio li').count())
    h.click('#pExp');h.wait_for_timeout(300);h.evaluate('window.print=()=>{}');h.click('#expPrint');h.wait_for_timeout(300)
    h.emulate_media(media='print');h.pdf(path=O+'pl_%d.pdf'%N,format='A4',print_background=True)
    b.close()
print(subprocess.run(['pdfinfo',O+'pl_%d.pdf'%N],capture_output=True,text=True).stdout.split('Pages:')[1].split('\n')[0].strip(),'Seiten',errs);srv.shutdown()
