# Fenster als Bottom Sheet: Kopfzeile mit X und Knöpfe immer sichtbar, Wischen, Nachfrage bei Eingaben, Animation, Tastatur, Computer
import os,sys,json
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8878);B='http://127.0.0.1:8878/';bad=[];O=os.environ.get('OUT','out')+'/'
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
def start(b,w,hh,touch,rm='no-preference'):
    S.DB.clear();h=b.new_context(viewport={'width':w,'height':hh},is_mobile=touch,has_touch=touch,device_scale_factor=2 if touch else 1,reduced_motion=rm).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1500);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(900);h.evaluate("X(`openTrip('lofoten');P.crew=['Pauline','Tom','Mia','Robin'];P.start='2027-08-14';P.end='2027-08-28';save()`)");h.wait_for_timeout(500);return h
with sync_playwright() as pw:
    b=pw.chromium.launch();h=start(b,390,780,True);X=lambda c:h.evaluate('c=>X(c)',c);cdp=h.context.new_cdp_session(h)
    show=lambda i:h.locator(f'#{i}.show').count()==1;box=lambda i:h.evaluate("i=>{const r=document.querySelector('#'+i+' .box').getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]}",i)
    def swipe(x,y,dy,steps=8,ms=16,hold=0,end=True):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for k in range(1,steps+1):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y+dy*k/steps}]});h.wait_for_timeout(ms)
        if hold:h.wait_for_timeout(hold)
        if end:cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    zu=lambda:(h.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))"),h.wait_for_timeout(450))
    # jedes Fenster: unten, volle Breite, X erreichbar, Knöpfe sichtbar
    F=[]
    for i in h.evaluate("[...document.querySelectorAll('.dlg')].map(d=>d.id).filter(i=>i!=='phDlg')"):
        X(f"dlgOn('{i}')");h.wait_for_timeout(560)
        r=h.evaluate("""i=>{const d=document.getElementById(i),b=d.querySelector('.box'),q=b.getBoundingClientRect(),must=['nameDlg','loginDlg','verDlg','cfDlg'].includes(i),x=b.querySelector('.dsx,.shx,.sth [data-dx]'),f=b.querySelector('.dsf:not(.dsn)'),o=[];
          if(Math.abs(q.bottom-innerHeight)>1||q.left>1||q.right<innerWidth-1||q.top<20)o.push('Lage');if(b.scrollWidth>b.clientWidth+1)o.push('breit');for(const s of[0,99999]){b.scrollTop=s;if(!must){const c=x.getBoundingClientRect(),e=document.elementFromPoint(c.x+c.width/2,c.y+c.height/2);if(!e||!x.contains(e)||c.width<40)o.push('X bei '+s)}if(f){const k=[...f.querySelectorAll('button')].filter(z=>z.offsetWidth);if(Math.abs(f.getBoundingClientRect().bottom-innerHeight)>1)o.push('Leiste '+s);for(const z of k){const c=z.getBoundingClientRect(),e=document.elementFromPoint(c.x+c.width/2,c.y+c.height/2);if(!z.contains(e))o.push('Knopf '+z.textContent)}}}return o}""",i)
        if r:F.append((i,r))
        zu()
    ok('alle Fenster: unten, X und Knöpfe immer erreichbar',not F,F)
    # Bewegung
    X("openTripDlg(P)");h.wait_for_timeout(90);a=box('tripDlg')[1];h.wait_for_timeout(600);e=box('tripDlg')[1];ok('fährt von unten herein',a>e+40,(a,e));h.click('#tripDlg .dsx');h.wait_for_timeout(110);m=box('tripDlg')[1];ok('fährt nach unten hinaus',not show('tripDlg') and m>e+20,(m,e));p=h.evaluate("getComputedStyle(document.getElementById('tripDlg')).pointerEvents");ok('beim Schließen nicht im Weg',p=='none');h.wait_for_timeout(400);ok('danach wirklich weg',not h.is_visible('#tripDlg'))
    # Wischen
    X("openTripDlg(P)");h.wait_for_timeout(600);t=box('tripDlg')[1];swipe(150,t+30,60,ms=30,hold=200,end=False);ok('folgt dem Finger',25<box('tripDlg')[1]-t<62,box('tripDlg')[1]-t);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});h.wait_for_timeout(600);ok('kurzer Zug federt zurück',show('tripDlg') and abs(box('tripDlg')[1]-t)<1)
    swipe(150,t+30,320,ms=20);h.wait_for_timeout(500);ok('weiter Zug schließt',not show('tripDlg') and not h.is_visible('#tripDlg'))
    X("openTripDlg(P)");h.wait_for_timeout(600);swipe(150,t+30,70,steps=4,ms=8);h.wait_for_timeout(500);ok('schneller Wisch schließt',not show('tripDlg'))
    X("openTripDlg(P)");h.wait_for_timeout(600);swipe(30,500,-260,ms=16);h.wait_for_timeout(500);s=h.evaluate("document.querySelector('#tripDlg .box').scrollTop");ok('Inhalt lässt sich scrollen',s>80 and show('tripDlg'),s)
    swipe(30,300,90,ms=25,hold=150);h.wait_for_timeout(500);ok('mitten im Inhalt: erst zurückscrollen, nicht schließen',show('tripDlg') and h.evaluate("document.querySelector('#tripDlg .box').scrollTop")<s and abs(box('tripDlg')[1]-t)<1)
    h.evaluate("document.querySelector('#tripDlg .box').scrollTop=0");swipe(30,230,330,ms=16);h.wait_for_timeout(500);ok('ganz oben im Inhalt: Wischen schließt',not show('tripDlg'))
    # Eingaben
    X("openTripDlg(P)");h.wait_for_timeout(500);h.fill('#tName','Anders');h.click('#tripDlg .dsx');h.wait_for_timeout(500);ok('X mit Eingaben: nachfragen',show('cfDlg') and show('tripDlg') and h.inner_text('#cfT')=='Eingaben verwerfen?');h.screenshot(path=O+'sheet_frage.png');h.click('#cfDlg .no');h.wait_for_timeout(450);ok('Abbrechen behält alles',show('tripDlg') and h.input_value('#tName')=='Anders')
    swipe(150,t+30,320,ms=20);h.wait_for_timeout(600);ok('Wischen mit Eingaben: nachfragen und zurückfedern',show('cfDlg') and abs(box('tripDlg')[1]-t)<1);q=box('cfDlg')[1];swipe(150,q+20,180,ms=10);h.wait_for_timeout(450);ok('Frage wegwischen heißt Abbrechen',not show('cfDlg') and show('tripDlg'))
    h.mouse.click(195,8);h.wait_for_timeout(450);ok('daneben tippen mit Eingaben: nachfragen',show('cfDlg'));h.click('#cfOk');h.wait_for_timeout(500);ok('Verwerfen',not show('tripDlg') and X('P.title')!='Anders')
    X("openTripDlg(P)");h.wait_for_timeout(500);ok('wieder frisch',h.input_value('#tName')!='Anders');h.mouse.click(195,8);h.wait_for_timeout(450);ok('daneben tippen ohne Eingaben schließt',not show('tripDlg'))
    X("openTripDlg(P)");h.wait_for_timeout(500);h.fill('#tName','Gespeichert');h.click('#tOk');h.wait_for_timeout(500);ok('Speichern ohne Nachfrage',not show('tripDlg') and not show('cfDlg') and X('P.title')=='Gespeichert')
    X("openTripDlg(P);toast('Gespeichert')");h.wait_for_timeout(600);z=h.evaluate("(()=>{const a=document.getElementById('toast').getBoundingClientRect(),b=document.querySelector('#tripDlg .dsf').getBoundingClientRect();return[a.bottom,b.top,a.height]})()");ok('Meldung liegt nicht auf den Knöpfen',z[2]>10 and z[0]<z[1],z);zu()
    # Anmeldung und Name lassen sich nicht wegwischen
    X("dlgOn('nameDlg')");h.wait_for_timeout(600);q=box('nameDlg')[1];swipe(150,q+25,300,ms=16);h.wait_for_timeout(500);ok('„Wer bist du?“ bleibt',show('nameDlg') and h.locator('#nameDlg .dsx').count()==0);zu()
    # Tastatur: sichtbarer Bereich wird kleiner
    X("openTripDlg(P)");h.wait_for_timeout(500);h.evaluate("document.documentElement.classList.add('kbd');document.documentElement.style.setProperty('--vvt','0px');document.documentElement.style.setProperty('--vvh','440px')");h.wait_for_timeout(200);q=box('tripDlg');ok('Tastatur offen: Fenster darüber',q[3]<=441 and q[1]>=10,q);h.evaluate("document.documentElement.classList.remove('kbd')");h.click('#tripDlg .dsx');h.wait_for_timeout(400)
    h.click('#tabs [data-tab=route]');h.evaluate("document.activeElement.blur()")
    # Detailkarte eines Punktes
    X("openSheet(P.stops[1].id)");h.wait_for_timeout(80);a=h.evaluate("document.getElementById('sheet').getBoundingClientRect().top");h.wait_for_timeout(600);e=h.evaluate("document.getElementById('sheet').getBoundingClientRect().top");ok('Detailkarte fährt herein',a>e+20,(a,e));swipe(120,e+40,260,ms=16);h.wait_for_timeout(450);ok('und lässt sich wegwischen',X('sel')==None and not h.is_visible('#sheet'));h.context.close()
    # wenig Bewegung gewünscht
    h=start(b,390,780,True,'reduce');h.evaluate("X(`openTripDlg(P)`)");h.wait_for_timeout(40);r=h.evaluate("document.querySelector('#tripDlg .box').getBoundingClientRect().bottom");ok('weniger Bewegung: sofort da',abs(r-780)<1,r);h.context.close()
    # Computer: mittig, Escape, Text markieren
    h=start(b,1200,850,False);X=lambda c:h.evaluate('c=>X(c)',c);X("openTripDlg(P)");h.wait_for_timeout(500);q=box('tripDlg');ok('Computer: mittig',abs((q[0]+q[2])/2-600)<2 and abs((q[1]+q[3])/2-425)<3 and h.is_visible('#tripDlg .dsx'),q)
    h.mouse.move(q[0]+80,q[1]+120);h.mouse.down();h.mouse.move(40,300);h.mouse.up();h.wait_for_timeout(200);ok('Maus beim Markieren nach außen gezogen: bleibt offen',show('tripDlg'));h.fill('#tName','Neu');h.keyboard.press('Escape');h.wait_for_timeout(300);ok('Escape mit Eingaben: nachfragen',show('cfDlg'));h.keyboard.press('Escape');h.wait_for_timeout(300);ok('Escape auf die Frage: abbrechen',show('tripDlg') and not show('cfDlg'));h.fill('#tName','x');h.click('#tNo');h.wait_for_timeout(300);ok('Abbrechen-Knopf schließt ohne Frage',not show('tripDlg') and not show('cfDlg'))
    b.close()
print(bad);srv.shutdown()
