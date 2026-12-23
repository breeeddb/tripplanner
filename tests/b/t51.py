import os,sys,json,re
sys.path.insert(0,'.')
# Buchungen, Heute-Ansicht, Wetter, Sonnenzeiten, Kalender-Export
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8851);B='http://127.0.0.1:8851/';bad=[];O=os.environ.get('OUT','out')+'/';WXN=[]
MOCK=open('mock.js').read()
import datetime as D
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'open-meteo.com' in u:
        WXN.append(u);H={'access-control-allow-origin':'*'}
        if 'archive' in u:
            a=D.date.fromisoformat(re.search(r'start_date=([\d-]+)',u)[1]);z=D.date.fromisoformat(re.search(r'end_date=([\d-]+)',u)[1]);n=(z-a).days+1
            return r.fulfill(status=200,content_type='application/json',headers=H,body=json.dumps({'timezone':'Europe/Oslo','daily':{'time':[str(a+D.timedelta(i)) for i in range(n)],'temperature_2m_max':[14]*n,'temperature_2m_min':[8]*n,'precipitation_sum':[2 if i%3==0 else 0 for i in range(n)]}}))
        a=D.date(2027,7,3);n=16
        return r.fulfill(status=200,content_type='application/json',headers=H,body=json.dumps({'timezone':'Europe/Oslo','daily':{'time':[str(a+D.timedelta(i)) for i in range(n)],'weather_code':[[0,2,3,61,80,95,45,71][i%8] for i in range(n)],'temperature_2m_max':[15.4+i%5 for i in range(n)],'temperature_2m_min':[7.6]*n,'precipitation_sum':[0,0,0,4.2]*4,'precipitation_probability_max':[0,10,25,80]*4}}))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
SET="""P.crew=['Robin','Pauline'];P.start='2027-07-01';P.end='2027-07-10';P.mealsOn=true;P.cookOn=true;const R=route();P.stops=P.stops.filter(s=>R.indexOf(s)<5);
 const Q=route(),v=[['Würzburg Hbf',49.80182,9.93573,'start','2027-07-01','2027-07-01','train'],['Hamburg',53.55,9.99,'transfer','2027-07-01','2027-07-01','train'],['Kopenhagen',55.676,12.566,'stay','2027-07-02','2027-07-04','train'],['Bodø',67.28,14.4,'stay','2027-07-05','2027-07-06','ferry'],['Reine; Lofoten, Süd',67.93,13.09,'goal','2027-07-06','2027-07-10','car']];
 Q.forEach((s,i)=>{const x=v[i];Object.assign(s,{name:x[0],lat:x[1],lng:x[2],role:x[3],arr:x[4],dep:x[5],mode:x[6],nights:dDiff(x[4],x[5]),u:Date.now()});delete s.geo});
 Object.assign(Q[0],{num:'ICE 1234',tdep:'08:05',tarr:'12:40'});Object.assign(Q[1],{num:'EN 345',tdep:'22:10',tarr:'06:30'});Object.assign(Q[2],{num:'SJ 94',tdep:'14:20',tarr:'11:05'});Object.assign(Q[3],{num:'MS Lofoten',tdep:'15:00',tarr:'18:15'});
 P.meals=[cleanMeal({id:'m20270703d',day:'2027-07-03',slot:'d',kind:'cook',dish:'Nudeln mit Pesto',cook:['Robin'],ing:['Nudeln']})];save()"""
with sync_playwright() as pw:
    b=pw.chromium.launch()
    def seite(w,hh,mob,cs,zeit,host):
        c=b.new_context(viewport={'width':w,'height':hh},is_mobile=mob,has_touch=mob,device_scale_factor=2,color_scheme=cs,timezone_id='Europe/Berlin',accept_downloads=True);p=c.new_page();p.clock.install(time=D.datetime.fromisoformat(zeit));p.on('pageerror',lambda e:bad.append(str(e)[:250]));p.on('dialog',lambda d:d.accept());p.route('**/*',rt)
        if host:p.goto(B+'host.html');p.wait_for_timeout(1100);p.fill('#liMail','schmuel@example.com');p.fill('#liPw','geheim');p.click('#liOk');p.wait_for_timeout(1300)
        else:p.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');p.wait_for_timeout(1600);p.evaluate("X(\"setMe('Robin')\")");p.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");p.wait_for_timeout(500);p.click('[data-tab=route]');p.wait_for_timeout(1500)
        return p
    X=lambda p,c:p.evaluate('c=>X(c)',c)
    h=seite(1366,900,False,'light','2027-04-10T10:00:00+02:00',True);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    ok('ohne Zeitraum keine Heute-Karte',not h.is_visible('#nowBx'));X(h,SET);h.wait_for_timeout(2500)
    t=h.inner_text('#nowBx').replace('\n',' ');ok('Countdown','82' in t and 'Langsam wird’s konkret' in t,t);W=X(h,'[400,366,365,233,181,180,91,90,31,30,15,14,8,7,4,3,2,1].map(cdSay)');ok('Spruch passt zur Zeit bis zum Start',W[0]==W[1]!=W[2]==W[3]==W[4]!=W[5]==W[6]!=W[7]==W[8]!=W[9]==W[10]!=W[11]==W[12]!=W[13]==W[14]=='Bald geht’s los'!=W[15]==W[16]!=W[17]=='Morgen geht’s los' and W[3]=='Noch Zeit zum Planen',W)
    ok('typisches Wetter am Halt','14° / 8°' in h.inner_text('#tl'),h.locator('.wxc').all_inner_texts());ok('Wetter wird gemerkt',len(WXN)>0);n=len(WXN);X(h,'render()');h.wait_for_timeout(600);ok('kein erneuter Abruf',len(WXN)==n,n)
    t=h.inner_text('#bkBx').replace('\n',' ');ok('Buchungen: Übersicht','0 von 7 gebucht' in t and '7 ohne Angabe' in t,t)
    h.click('[data-bklist]');h.wait_for_timeout(200);ok('Liste vollständig',h.locator('#blList li').count()==7,h.locator('#blList b').all_inner_texts())
    h.locator('#blList button').first.click();h.wait_for_timeout(200);h.click('[data-bst=ok]');h.fill('#bkN','DB99X');h.select_option('#bkTo',index=1);h.screenshot(path=O+'buchung_dlg.png');h.click('#bkForm .ok');h.wait_for_timeout(400);ok('Ticket gilt für zwei Fahrten',X(h,"route().slice(0,3).map(s=>[s.lbs||'',s.lbn||''].join())")==['ok,DB99X','ok,DB99X',','])
    h.locator('#blList button').nth(3).click();h.wait_for_timeout(150);h.click('[data-bst=open]');h.fill('#bkD','2027-04-14');h.click('#bkForm .ok');h.wait_for_timeout(300);h.locator('#blList button').nth(4).click();h.click('[data-bst=res]');h.fill('#bkD','2027-05-20');h.fill('#bkN','BOD-7');h.click('#bkForm .ok');h.wait_for_timeout(400);h.screenshot(path=O+'buchungen_liste.png')
    h.keyboard.press('Escape');h.wait_for_timeout(200);t=h.inner_text('#bkBx').replace('\n',' ');ok('Karte nennt nächste Frist','2 von 7 gebucht' in t and 'in 4 Tagen' in t,t);ok('gespeichert',any(v.get('lbn')=='DB99X' for v in S.DB.values()))
    h.locator('.panel').screenshot(path=O+'route_pc.png')
    # Sonnenzeiten gegen bekannte Werte
    s=X(h,"[sunOf(49.8,9.94,'2026-06-21'),sunOf(52.52,13.4,'2026-12-21'),sunOf(67.93,13.09,'2027-07-06'),sunOf(67.93,13.09,'2027-12-21'),sunOf(-33.92,18.42,'2027-01-15')]");f=lambda ms:D.datetime.fromtimestamp(ms/1000,D.timezone.utc);m=lambda ms:f(ms).hour*60+f(ms).minute
    ok('Sonnenzeiten plausibel',abs(m(s[0][0])-(3*60+10))<6 and abs(m(s[0][1])-(19*60+34))<6 and abs(m(s[1][0])-(7*60+15))<4 and abs(m(s[1][1])-(14*60+54))<4 and s[2]=='day' and s[3]=='night' and abs(m(s[4][0])-(3*60+48))<6 and abs(m(s[4][1])-(18*60))<6,[str(f(x[0]))[11:16]+'-'+str(f(x[1]))[11:16] if isinstance(x,list) else x for x in s])
    # Kalender
    h.click('#icBtn');h.wait_for_timeout(200);t=h.inner_text('#icN');h.screenshot(path=O+'kalender_dlg.png')
    with h.expect_download() as dl:h.click('#icOk')
    raw=open(dl.value.path(),'rb').read();tx=raw.decode();un=tx.replace('\r\n ','')
    ok('ICS: Aufbau',tx.startswith('BEGIN:VCALENDAR\r\n') and tx.endswith('END:VCALENDAR\r\n') and un.count('BEGIN:VEVENT')==un.count('END:VEVENT')==9 and all(len(l)<=75 for l in raw.split(b'\r\n')),(t,un.count('BEGIN:VEVENT'),dl.value.suggested_filename))
    ok('ICS: Nachtzug endet am nächsten Tag','DTSTART:20270701T221000' in un and 'DTEND:20270702T063000' in un);ok('ICS: Sonderzeichen maskiert','Reine\\; Lofoten\\, Süd' in un);ok('ICS: Übernachtung ganztägig','DTSTART;VALUE=DATE:20270702\r\nDTEND;VALUE=DATE:20270704' in un);ok('ICS: Frist und Erinnerung','Frist: Kopenhagen' in un and 'TRIGGER:-PT2H' in un,re.findall('SUMMARY:.*',un))
    try:
        import icalendar;c=icalendar.Calendar.from_ical(raw);ok('ICS: fremder Leser versteht sie',len([1 for _ in c.walk('VEVENT')])==9)
    except ImportError:print('       (icalendar nicht installiert)')
    ok('Google-Link je Termin',h.locator('#icList a').count()==9 and 'dates=20270701T080500/20270701T124000' in ' '.join(h.locator('#icList a').evaluate_all('a=>a.map(x=>x.href)')));h.keyboard.press('Escape')
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'};h.context.close()
    # unterwegs, als Crew
    for zeit,cs,w in [('2027-07-03T18:00:00+02:00','light',390),('2027-07-06T13:30:00+02:00','dark',390),('2027-07-02T05:00:00+02:00','light',320)]:
        c=seite(w,844,True,cs,zeit,False);t=c.inner_text('#nowBx').replace('\n',' ');print(zeit[:16],w,t);tag=zeit[8:10]
        if tag=='03':ok('Heute: Ort, Bett, Kochdienst, Wetter','Heute in Kopenhagen' in t and 'Tag 3 von 10' in t and 'Übernachtung in Kopenhagen' in t and 'du kochst' in t and '15° / 8°' in t);c.click('#nowBx [data-nd]:nth-of-type(2)');c.wait_for_timeout(200);t=c.inner_text('#nowBx').replace('\n',' ');ok('blättern: morgen mit Fahrt','Morgen' in t and '14:20' in t and 'SJ 94' in t,t);c.click('#nowBx .td');c.wait_for_timeout(150)
        if tag=='06':ok('nächste Fahrt mit Restzeit','in 1 Std. 30 Min.' in t and 'MS Lofoten' in t and 'Mitternachtssonne' in t)
        if tag=='02':ok('Nachtzug: Ankunft und Buchung','Ankunft in Kopenhagen um 06:30' in t and 'DB99X' in t)
        ok('nichts läuft aus dem Bild',c.evaluate('document.documentElement.scrollWidth<=innerWidth'));ok('Crew kann Buchungen nur lesen',c.locator('[data-bkedit]').count()==0 and c.is_visible('#bkBx'))
        c.locator('.panel').screenshot(path=O+f'heute_{tag}_{w}_{cs}.png')
        if tag=='03':c.locator('.wxc:not(:empty)').first.click();c.wait_for_timeout(200);c.screenshot(path=O+'wetter_dlg.png');ok('Wetter je Tag mit Sonnenzeiten',c.locator('#wxList li').count()==3 and 'Sonne ' in c.inner_text('#wxList'),c.inner_text('#wxList').replace('\n',' '))
        c.context.close()
    b.close()
print(bad);srv.shutdown()
