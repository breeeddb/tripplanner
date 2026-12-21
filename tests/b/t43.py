import os,sys,json
sys.path.insert(0,'.')
from srv import start
from playwright.sync_api import sync_playwright
srv=start(8843);B='http://127.0.0.1:8843/';errs=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
def setup(pg):
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    def rt(r):
        u=r.request.url
        if u.startswith('http://127.0.0.1'):return r.continue_()
        if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
        if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
        return r.abort()
    pg.route('**/*',rt)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True).new_page();setup(h)
    X=lambda c:h.evaluate('c=>X(c)',c)
    h.goto(B+'host.html');h.wait_for_timeout(1200);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500)
    (h.click('[data-upload]') if h.locator('[data-upload]').is_visible() else None);h.wait_for_timeout(800);h.locator('.trip').first.click();h.wait_for_timeout(1000)
    # Ausgangslage: Robin mit Kommentar und Packliste
    X("P.crew=['Robin','Jonas'];P.comments.push({id:'cR',t:tStops(P)[1].id,who:'Robin',text:'Super!',at:Date.now(),byUid:'x'});P.pack.push(cleanTrip({pack:[{id:'kR',text:'Zelt',by:'Robin',whos:['Robin'],cat:'',u:1}]}).pack[0]);save()")
    h.click('#setBtn');h.wait_for_timeout(400);h.fill('#tStart','2027-08-14');h.fill('#tEnd','2027-08-28')
    print('Liste:',h.inner_text('#tcList').replace('\n',' | '))
    # hinzufügen per Enter + doppelt
    h.fill('#tcIn','Mira');h.press('#tcIn','Enter');h.fill('#tcIn','robin');h.click('#tcAdd');print('Doppelt:',h.inner_text('#tErr'))
    h.fill('#tcIn','');h.screenshot(path=O+'crew_liste.png')
    # Robin bearbeiten: umbenennen, Profilbild, vegetarisch
    h.locator('[data-tce]').first.click();h.wait_for_timeout(300)
    h.fill('#pfName','Robin K.');h.click('[data-pft="veg"]');h.fill('#pfNote','kein Koriander')
    h.click('#pfAvBtn');h.wait_for_timeout(200);print('Avatar-Titel:',h.inner_text('#aT'));h.locator('#avGrid [data-av]').nth(2).click();h.click('#avOk');h.wait_for_timeout(200)
    h.screenshot(path=O+'crew_profil.png');h.click('#pfForm .ok');h.wait_for_timeout(200)
    print('Liste nachher:',h.inner_text('#tcList').replace('\n',' | '))
    # Jonas entfernen (Rückfrage)
    h.once('dialog',lambda d:(print('Rückfrage:',d.message.split('\n')[0]),d.accept()));h.locator('[data-tcx]').nth(1).click();h.wait_for_timeout(200)
    h.click('#tOk');h.wait_for_timeout(600);print('Fehler:',h.inner_text('#tErr'))
    print('Crew:',X("JSON.stringify(P.crew)"),'Umbenannt:',X("JSON.stringify(P.ren)"))
    print('Kommentar jetzt von:',X("P.comments.find(c=>c.id==='cR').who"),'Packliste:',X("JSON.stringify(P.pack.find(k=>k.id==='kR').whos)"))
    print('Profilbild:',X("!!avParse(P.av['Robin K.'])"),'Essen:',X("JSON.stringify(P.diet['Robin K.'])"))
    # Crew-Gerät folgt der Umbenennung
    print('Crew-Gerät „Robin“ heißt jetzt:',X("renTo(P,'Robin')"))
    # Abbrechen verwirft
    h.click('#setBtn');h.wait_for_timeout(300);h.fill('#tcIn','Temp');h.click('#tcAdd');h.click('#tNo');h.wait_for_timeout(200);print('nach Abbrechen:',X("JSON.stringify(P.crew)"))
    # Neuer Trip mit Profil
    X("showTrips()");h.wait_for_timeout(300);h.click('#newTrip');h.fill('#tName','Skitrip');h.fill('#tStart','2027-02-10');h.fill('#tEnd','2027-02-14')
    h.fill('#tcIn','Lea');h.click('#tcAdd');h.locator('[data-tce]').first.click();h.click('[data-pft="gf"]');h.click('#pfForm .ok');h.click('#tOk');h.wait_for_timeout(800)
    print('Neuer Trip:',X("JSON.stringify([P.title,P.crew,P.diet.Lea&&P.diet.Lea.tags])"))
    b.close()
print(errs);srv.shutdown()
