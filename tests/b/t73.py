# Zurück-Geste auf Android: schließt erst Offenes, verlässt dann die Reise und fragt auf der Hauptseite nach
import os,sys
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8874);B='http://127.0.0.1:8874/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read();UA='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
def start(b,ua,cs='light',cw=False):
    S.DB.clear();h=b.new_context(viewport={'width':390,'height':780},is_mobile=True,has_touch=True,device_scale_factor=2,user_agent=ua,color_scheme=cs,reduced_motion='reduce').new_page();h.add_init_script("addEventListener('keydown',e=>{if(e.key==='Escape')e.stopImmediatePropagation()},true)" if cw else 'delete window.CloseWatcher');h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto('about:blank');h.goto(B+'host.html');h.wait_for_timeout(1500);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(600);return h
with sync_playwright() as pw:
    b=pw.chromium.launch();h=start(b,UA);X=lambda c:h.evaluate('c=>X(c)',c)
    def back():h.evaluate('setTimeout(()=>history.back(),10)');h.wait_for_timeout(350)
    show=lambda i:h.locator(f'#{i}.show').count()==1
    X("showTrips();openTrip('lofoten')");h.wait_for_timeout(400);h.click('#tabs [data-tab=notes]');h.wait_for_timeout(300)
    ok('Vorrat im Verlauf angelegt',X('zPos')==8)
    # Fenster ohne Eingaben: schließt sofort
    X("openTripDlg(P)");h.wait_for_timeout(100);back();ok('Zurück schließt das offene Fenster',not show('tripDlg') and X("view")=='trip' and not show('cfDlg'))
    # mit Eingaben: fragt nach
    X("openTripDlg(P)");h.wait_for_timeout(100);h.fill('#tName','Neuer Name');back();ok('Eingaben: erst nachfragen',show('cfDlg') and show('tripDlg') and h.inner_text('#cfT')=='Eingaben verwerfen?');h.screenshot(path=O+'zurueck_eingaben.png')
    h.click('#cfDlg .no');h.wait_for_timeout(200);ok('Abbrechen: alles noch da',show('tripDlg') and h.input_value('#tName')=='Neuer Name');back();h.click('#cfOk');h.wait_for_timeout(200);ok('Verwerfen schließt',not show('tripDlg') and X('P.title')!='Neuer Name')
    X("openTripDlg(P)");h.wait_for_timeout(100);back();ok('danach wieder ohne Frage',not show('tripDlg') and not show('cfDlg'))
    # zwei Fenster übereinander: nur das obere
    X("dlgOn('stDlg');dlgOn('abDlg')");h.mouse.click(195,770);h.wait_for_timeout(100);X("dlgOn('stDlg');dlgOn('abDlg')");back();ok('nur das oberste Fenster',show('stDlg') and not show('abDlg'));back();ok('dann das nächste',not show('stDlg') and X('view')=='trip')
    # Kartenmodus, Vollbild, Detailkarte
    h.click('#tabs [data-tab=route]');h.wait_for_timeout(200);X("setPin(true)");back();ok('Punkt setzen abgebrochen',X('pinMode')==False and X('view')=='trip')
    X("setFs(true)");h.wait_for_timeout(200);back();ok('Vollbild beendet',X("document.body.classList.contains('fs')")==False and X('view')=='trip')
    X("sel=P.stops[1].id;render()");h.wait_for_timeout(200);back();ok('Detailkarte zu',X('sel')==None and X('view')=='trip')
    # angefangene Notiz
    h.click('#tabs [data-tab=notes]');h.wait_for_timeout(200);ta=h.locator('#vNotes textarea:visible').first
    if ta.count():
        ta.fill('Halb fertig');back();ok('angefangener Text: nachfragen',show('cfDlg') and h.inner_text('#cfT')=='Reise verlassen?');h.click('#cfDlg .no');h.wait_for_timeout(200);ok('Text noch da',ta.input_value()=='Halb fertig');ta.fill('')
    else:ok('Notizfeld gefunden',False)
    back();ok('Zurück führt zur Hauptseite',X('view')=='trips' and not show('cfDlg'))
    h.mouse.click(5,5);h.wait_for_timeout(100)
    if h.locator('#meBtn').is_visible():
        h.click('#meBtn');h.wait_for_timeout(100);back();ok('Profilmenü zu',h.evaluate("document.getElementById('meMenu').hidden") and not show('cfDlg'))
    back();ok('Hauptseite: Frage vor dem Schließen',show('cfDlg') and h.inner_text('#cfT') in('App schließen?','Seite verlassen?'),h.inner_text('#cfT'));h.screenshot(path=O+'zurueck_frage.png')
    h.wait_for_timeout(300);ok('nächstes Zurück würde wirklich schließen',X('zPos')==0 and h.evaluate('history.state')==None)
    h.click('#cfDlg .no');h.wait_for_timeout(200);ok('Abbrechen: bleibt offen und wieder geschützt',not show('cfDlg') and X('zPos')==8);back();ok('fragt erneut',show('cfDlg'))
    h.wait_for_timeout(300);h.evaluate('setTimeout(()=>history.back(),50)');h.wait_for_timeout(900);ok('zweimal Zurück verlässt die Seite',not h.url.startswith(B),h.url);h.context.close()
    # Bestätigen mit dem Knopf
    h=start(b,UA);X("showTrips()");h.mouse.click(5,5);h.wait_for_timeout(100);back();h.click('#cfOk');h.wait_for_timeout(1300);ok('Knopf schließt',h.is_closed() or not h.url.startswith(B),'' if h.is_closed() else h.url)
    if not h.is_closed():h.context.close()
    # Nach dem Neuladen zählt der Vorrat weiter
    h=start(b,UA);X("showTrips();openTrip('lofoten')");h.mouse.click(5,5);h.wait_for_timeout(100);h.reload();h.wait_for_timeout(2000);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(2000)
    if X('view')!='trip' and X('T.trips.length')==0:h.click('[data-upload]');h.wait_for_timeout(500);X("openTrip('lofoten')")
    ok('nach dem Neuladen',X('zPos')==8 and X('view')=='trip',X('zPos'));back();ok('Zurück nach dem Neuladen',h.url.startswith(B) and X('view')=='trips',h.url);h.context.close()
    # Anmeldung offen: Zurück schließt sie nicht, sondern fragt
    h=start(b,UA);X("showTrips();showLogin()");h.mouse.click(195,770);h.wait_for_timeout(100);back();ok('Anmeldung bleibt',show('loginDlg') and show('cfDlg'));h.context.close()
    # Weg 1: CloseWatcher. Escape löst im Test dieselbe Anfrage aus wie die Zurück-Geste (die Escape-Behandlung der App ist dafür abgeschaltet)
    h=start(b,UA,cw=True);esc=lambda:(h.keyboard.press('Escape'),h.wait_for_timeout(300))
    ok('CW: Verlauf bleibt leer',X('ZCW')==True and X('zPos')==0);n0=h.evaluate('history.length')
    X("showTrips();openTrip('lofoten');openTripDlg(P);dlgOn('abDlg')");h.wait_for_timeout(200);esc();ok('CW: oberstes Fenster zu',show('tripDlg') and not show('abDlg'));esc();ok('CW: nächstes Fenster zu',not show('tripDlg') and X('view')=='trip')
    esc();ok('CW: zur Hauptseite',X('view')=='trips' and not show('cfDlg'));esc();ok('CW: fragt',show('cfDlg'));ok('CW: nächstes Zurück geht an Android',X('zW.length')==0);esc();ok('CW: nichts fängt es mehr ab',show('cfDlg'))
    h.click('#cfDlg .no');h.wait_for_timeout(200);ok('CW: nach Abbrechen wieder geschützt',not show('cfDlg') and X('zW.length')>=1);ok('CW: keine neuen Verlaufseinträge',h.evaluate('history.length')==n0)
    # Ohne jede Berührung zwischendurch: viele Zurück hintereinander, jedes genau ein Schritt
    for i in range(3):h.mouse.click(5,5);h.wait_for_timeout(300)
    X("openTrip('lofoten');openTripDlg(P);dlgOn('stDlg');dlgOn('abDlg')");r=[]
    for i in range(5):esc();r.append(X("(zTop()?zTop().id:'-')+':'+view"))
    ok('CW: fünf schnelle Zurück, je ein Schritt',r==['stDlg:trip','tripDlg:trip','-:trip','-:trips','cfDlg:trips'],r);h.click('#cfDlg .no');h.wait_for_timeout(200)
    for i in range(12):h.mouse.click(5,5)
    h.wait_for_timeout(100);ok('CW: begrenzt',X('zW.length')<=8);h.context.close()
    # Andere Geräte bleiben unberührt
    h=start(b,'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile Safari/604.1');h.mouse.click(5,5);h.wait_for_timeout(100);ok('iPhone: kein Eingriff in den Verlauf',X('zPos')==0 and h.evaluate('history.state')==None);h.context.close()
    b.close()
print(bad);srv.shutdown()
