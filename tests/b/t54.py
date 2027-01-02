import os,sys,json,base64,struct
sys.path.insert(0,'.')
from fragen import ja
# Fotos in der Reisekasse: verkleinern, speichern, ansehen, Rechte, löschen, Sicherung
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8854);B='http://127.0.0.1:8854/';bad=[];O=os.environ.get('OUT','out')+'/';os.makedirs(O,exist_ok=True)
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
MK="""async([w,h,art])=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.fillStyle='#e9e6dd';x.fillRect(0,0,w,h);
 if(art==='zettel'){x.fillStyle='#222';x.font=Math.round(w/26)+'px monospace';for(let i=0,y=w/12;y<h-20;y+=w/19,i++)x.fillText('Artikel '+String(i).padStart(3,'0')+'   '+(i*1.37).toFixed(2)+' NOK  A',w/14,y)}
 else{const d=x.getImageData(0,0,w,h);for(let i=0;i<d.data.length;i+=4){d.data[i]=Math.random()*255;d.data[i+1]=(i/4%w)/w*255;d.data[i+2]=Math.random()*255}x.putImageData(d,0,0)}
 return c.toDataURL('image/jpeg',.95).split(',')[1]}"""
with sync_playwright() as pw:
    b=pw.chromium.launch();S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    def host(w=1366,cs='light'):
        h=b.new_context(viewport={'width':w,'height':900},color_scheme=cs,accept_downloads=True).new_page();h.on('pageerror',lambda e:bad.append('host '+str(e)[:200]));h.on('dialog',lambda d:d.accept());h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);return h
    del S.DB['trips/lofoten/secret/key'];h=host();h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X=lambda c,p=None:(p or h).evaluate('c=>X(c)',c)
    X("P.crew=['Robin','Pauline'];save()");h.wait_for_timeout(400);S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    F={}
    for n,a in {'zettel':[1400,5200,'zettel'],'foto':[4000,3000,'bunt'],'klein':[300,200,'zettel']}.items():F[n]=O+n+'.jpg';open(F[n],'wb').write(base64.b64decode(h.evaluate(MK,a)))
    # EXIF-Drehung (Hochformat vom Handy: Orientation 6)
    raw=open(F['klein'],'rb').read();ex=b'Exif\0\0II*\0\x08\0\0\0\x01\0\x12\x01\x03\0\x01\0\0\0\x06\0\0\0\0\0\0\0';F['dreh']=O+'dreh.jpg';open(F['dreh'],'wb').write(raw[:2]+b'\xff\xe1'+struct.pack('>H',len(ex)+2)+ex+raw[2:]);F['kaputt']=O+'kaputt.heic';open(F['kaputt'],'wb').write(b'nix'*50)
    def crew(n,w=390,cs='light'):
        f=b.new_context(viewport={'width':w,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme=cs).new_page();f.on('pageerror',lambda e:bad.append('crew '+str(e)[:200]));f.on('dialog',lambda d:d.accept());f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1600);f.evaluate("n=>X('setMe('+JSON.stringify(n)+')')",n);f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(400);f.click('[data-tab=kasse]');f.wait_for_timeout(300);return f
    f=crew('Robin');f.click('[data-knew]');f.wait_for_timeout(200);ok('Kamera und Auswahl angeboten',f.locator('.phadd:visible').count()==2 and f.locator('[data-phi][capture]').count()==1)
    f.fill('#kaAmt','84,50');f.fill('#kaTi','Einkauf Rema 1000');f.set_input_files('.phadd:not(.cam) input',[F['zettel'],F['foto'],F['dreh'],F['kaputt']]);f.wait_for_function("X('PHB')===0",timeout=20000);f.wait_for_timeout(200)
    ok('drei Bilder da, kaputtes gemeldet',f.locator('.pht img').count()==3 and 'nicht gelesen' in f.inner_text('#toast'),f.inner_text('#toast'))
    m=f.evaluate("Promise.all([...document.querySelectorAll('.pht img')].map(async i=>{await i.decode();return[i.naturalWidth,i.naturalHeight,i.src.length]}))");ok('klein genug für die Datenbank',all(x[2]<=420000 for x in m),m);ok('langer Zettel bleibt breit genug',m[0][0]>=700,m[0]);ok('Handyfoto richtig gedreht',m[2][0]<m[2][1],m[2])
    f.evaluate("document.querySelector('#toast').classList.remove('show');document.querySelector('#kaPhW').scrollIntoView({block:'center'})");f.wait_for_timeout(300);f.screenshot(path=O+'foto_dlg_390.png')
    ok('vor dem Speichern liegt nichts in der Datenbank',not any(v.get('t')=='#img' for v in S.DB.values()))
    f.click('#kaForm .ok');f.wait_for_timeout(900);I={k:v for k,v in S.DB.items() if v.get('t')=='#img'};E=[v for v in S.DB.values() if v.get('t')=='#exp'];ok('drei Fotos gespeichert, Ausgabe verweist darauf',len(I)==3 and len(E[0]['ph'])==3 and all(v['byUid'].startswith('anon') for v in I.values()),E[0]['ph'])
    ok('Fotos werden nicht mit der Liste geladen',X("P.comments.filter(c=>c.t==='#img').length",f)==0 and 'd' not in E[0]);f.screenshot(path=O+'foto_liste_390.png')
    zb=base64.b64decode(next(v for k,v in I.items() if k.endswith(E[0]['ph'][0]))['d'].split(',')[1]);open(O+'zettel_klein.jpg','wb').write(zb);ok('keine Kameradaten im Foto',all(b'Exif' not in base64.b64decode(v['d'].split(',')[1]) for v in I.values()))
    # andere Person
    g=crew('Pauline',360,'dark');ok('andere sehen den Foto-Knopf',g.locator('[data-kph]').inner_text().strip()=='3' and g.locator('[data-ked]').count()==0);g.click('[data-kph]');g.wait_for_timeout(700);ok('Foto öffnet groß',g.locator('#phW img').count()==1 and '1 von 3' in g.inner_text('#phT'),g.inner_text('#phT'));g.screenshot(path=O+'foto_gross_360.png')
    r=g.evaluate("(()=>{const i=document.querySelector('#phW img').getBoundingClientRect();return[i.left>=0,i.right<=innerWidth,i.top>=40,i.bottom<=innerHeight]})()");ok('Foto passt ganz ins Bild',all(r),r)
    g.click('#phW img');g.wait_for_timeout(200);ok('Antippen vergrößert',g.evaluate("document.querySelector('#phW img').getBoundingClientRect().width>=900"));g.click('#phW img');g.click('#phNext');g.wait_for_timeout(300);ok('blättern','2 von 3' in g.inner_text('#phT') and g.locator('#phSave').is_visible());g.click('#phDlg [data-dx]');g.wait_for_timeout(450);ok('schließt',not g.is_visible('#phDlg'))
    ok('nichts läuft aus dem Bild',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    # ändern: ein Foto weg
    f.click('[data-ked]');f.wait_for_timeout(500);ok('Fotos beim Ändern wieder da',f.locator('.pht img').count()==3);f.click('[data-phx="1"]');f.click('#kaForm .ok');f.wait_for_timeout(800);I2=[k for k,v in S.DB.items() if v.get('t')=='#img'];E=[v for v in S.DB.values() if v.get('t')=='#exp'];ok('entferntes Foto ist gelöscht, Rest bleibt',len(I2)==2 and len(E)==1 and len(E[0]['ph'])==2)
    f.click('[data-ked]');f.wait_for_timeout(300);f.set_input_files('.phadd:not(.cam) input',[F['klein']]*4);f.wait_for_function("X('PHB')===0",timeout=20000);f.wait_for_timeout(200);ok('höchstens vier',f.locator('.pht').count()==4 and f.locator('.phadd').count()==0);f.click('#kaDlg [data-dx]');f.wait_for_timeout(300);ok('Abbrechen speichert nichts',sum(v.get('t')=='#img' for v in S.DB.values())==2)
    # untergeschobener Inhalt wird nicht angezeigt
    S.DB['trips/lofoten/comments/phboese']={'t':'#img','d':'data:text/html;base64,PHNjcmlwdD4=','byUid':'x'};X("phOpen([{id:'phboese'}],0,'x')",g);g.wait_for_timeout(500);ok('nur echte Bilder werden gezeigt',g.locator('#phW img').count()==0 and 'nicht verfügbar' in g.inner_text('#phW'));del S.DB['trips/lofoten/comments/phboese']
    # Sicherung und Wiederherstellung
    h.click('#allTrips');h.wait_for_timeout(400)
    with h.expect_download() as dl:h.click('#bkSave')
    p=O+'sicherung.json';dl.value.save_as(p);J=json.load(open(p));ok('Sicherung enthält die Fotos',len(J['imgs']['lofoten'])==2)
    h.wait_for_timeout(300);X("(()=>{const t=T.trips[0];delTrip(t);T.trips=[];P=null;showTrips()})()");h.wait_for_timeout(800);ok('Trip löschen löscht auch die Fotos',not any(k.startswith('trips/lofoten/comments') for k in S.DB),[k for k in S.DB][:5])
    h.set_input_files('#bkLoad',p);ja(h);h.wait_for_timeout(1200);ok('Wiederherstellen bringt sie zurück',sum(v.get('t')=='#img' for v in S.DB.values())==2 and any(v.get('ph') for v in S.DB.values()),([(k,v.get('t'),v.get('ph')) for k,v in S.DB.items() if 'comments' in k],h.inner_text('#toast'),[t for t in S.DB if t.count('/')==1]))
    b.close()
print(bad);srv.shutdown()
