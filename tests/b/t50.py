import os,sys,json,random
sys.path.insert(0,'.')
# Reisekasse: Ausgaben, Währung, Anteile, Ausgleich, Rechte der Crew, Umbenennen
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8850);B='http://127.0.0.1:8850/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
FXJ=[{"date":"2026-12-23","base":"EUR","quote":"NOK","rate":10.6317},{"date":"2026-12-23","base":"EUR","quote":"SEK","rate":11.2535},{"date":"2026-12-23","base":"EUR","quote":"ZAR","rate":19.0285}]
def rt(r):
    u=r.request.url
    if u.startswith('http://127'):return r.continue_()
    if 'firebase-app-compat' in u:return r.fulfill(status=200,content_type='text/javascript',body=MOCK)
    if 'gstatic.com/firebasejs' in u:return r.fulfill(status=200,content_type='text/javascript',body='')
    if 'frankfurter' in u:return r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=json.dumps(FXJ))
    return r.abort()
def ok(n,v,x=''):
    print(('ok    ' if v else 'FEHLER'),n,x)
    if not v:bad.append(n)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    h=b.new_context(viewport={'width':1366,'height':900},color_scheme='dark').new_page();h.on('pageerror',lambda e:bad.append('host '+str(e)[:200]));h.on('dialog',lambda d:d.accept());h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1100);h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1300);h.click('[data-upload]');h.wait_for_timeout(700);h.locator('.trip').first.click();h.wait_for_timeout(700)
    X=lambda c,p=h:p.evaluate('c=>X(c)',c)
    X("P.crew=['Robin','Pauline','Tom'];save()");h.wait_for_timeout(400)
    # Zufallsprobe: Anteile ergeben immer genau den Betrag, Ausgleich bringt alle auf 0
    r=X("""(()=>{let e=[];for(let k=0;k<400;k++){const N=['A','B','C','D','E'].slice(0,2+k%4),L=[];for(let i=0;i<1+k%7;i++){const fw=N.filter(()=>Math.random()<.7);if(!fw.length)fw.push(N[0]);const cur=Math.random()<.5?'EUR':'NOK',amt=Math.round(Math.random()*30000)/100+.01,own=Math.random()<.3,sh={};if(own){let l=Math.round(amt*100);fw.forEach((n,j)=>{const v=j===fw.length-1?l:Math.floor(l*Math.random());l-=v;if(v)sh[n]=v/100})}L.push(cleanExp({id:'x'+k+i,k:'exp',amt,cur,rate:10.6317,payer:N[i%N.length],fw,sh,day:'2026-01-01'}))}
      const t={host:'A',crew:N.slice(1),comments:L};for(const c of L){const s=kShares(c);if(s.reduce((a,x)=>a+x[1],0)!==kC(c)||s.some(x=>x[1]<0))e.push('Anteil '+JSON.stringify(c))}const B=kBal(t),S2=kSettle(B);if(S2.length>N.length-1+0)e.push('zu viele');for(const[a,b2,v]of S2){if(!(v>0)||a===b2)e.push('0');B.set(a,B.get(a)+v);B.set(b2,B.get(b2)-v)}if([...B.values()].some(v=>v))e.push('Rest')}return e.slice(0,3)})()""");ok('400 Zufallsrechnungen gehen auf',r==[],r)
    h.click('[data-tab=kasse]');h.wait_for_timeout(200);ok('leere Kasse erklärt sich','Wer unterwegs' in h.inner_text('#vKasse'))
    def neu(p,amt,cur=None,ti='',payer=None,ohne=(),cat=None,own=None):
        p.click('[data-knew]');p.wait_for_timeout(150);p.fill('#kaAmt',amt)
        if cur:p.select_option('#kaCur',cur);p.wait_for_timeout(350)
        p.fill('#kaTi',ti)
        if payer:p.click(f'#kaPay [data-kp="{payer}"]')
        for n in ohne:p.click(f'#kaFor [data-kf="{n}"]')
        if cat:p.click(f'#kaCat [data-kc="{cat}"]')
        if own:
            p.check('#kaOwn')
            for n,v in own.items():p.fill(f'#kaShr [data-ks="{n}"]',v)
    neu(h,'100','EUR','Hostel Kopenhagen',cat='schlaf');h.screenshot(path=O+'kasse_dlg_pc.png');ok('pro Person sichtbar','25,00' in h.inner_text('#kaPer'),h.inner_text('#kaPer'));h.click('#kaForm .ok');h.wait_for_timeout(400)
    neu(h,'450','NOK','Einkauf',payer='Robin',cat='einkauf');ok('Kurs kommt automatisch',h.input_value('#kaRate')=='10,6317' and '42,33' in h.inner_text('#kaEur'),h.input_value('#kaRate')+' '+h.inner_text('#kaEur'));h.click('#kaForm .ok');h.wait_for_timeout(400)
    neu(h,'30','EUR','Pizza',payer='Pauline',ohne=('Tom','Robin'),own={'Pauline':'12','Schmül':'17'});h.click('#kaForm .ok');ok('falsche Anteile werden abgelehnt','29,00' in h.inner_text('#kaErr'),h.inner_text('#kaErr'));h.fill('#kaShr [data-ks="Schmül"]','18');ok('Anteile gehen auf','genau auf' in h.inner_text('#kaShr .sum'));h.click('#kaForm .ok');h.wait_for_timeout(400)
    neu(h,'abc');h.click('#kaForm .ok');ok('Text als Betrag abgelehnt','Betrag' in h.inner_text('#kaErr'));h.click('#kaDlg [data-dx]')
    B1=dict(X("[...kBal(P)]"));ok('Salden stimmen',B1=={'Schmül':10000-2500-1058-1800,'Robin':4233-2500-1058,'Pauline':3000-2500-1058-1200,'Tom':-2500-1059} or (sum(B1.values())==0 and abs(B1['Schmül']-4642)<=1 and abs(B1['Robin']-675)<=1),B1)
    ok('in der Datenbank ohne fremde Felder',all('text' not in v for k,v in S.DB.items() if v.get('t')=='#exp') and sum(v.get('t')=='#exp' for v in S.DB.values())==3)
    h.screenshot(path=O+'kasse_pc_dunkel.png',full_page=True)
    S.DB['trips/lofoten/secret/key']={'k':'GEHEIMGEHEIM12'}
    f=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme='light').new_page();f.on('pageerror',lambda e:bad.append('crew '+str(e)[:200]));f.on('dialog',lambda d:d.accept());f.route('**/*',rt);f.goto(B+'index.html?trip=lofoten&k=GEHEIMGEHEIM12');f.wait_for_timeout(1600);f.evaluate("X(\"setMe('Pauline')\")");f.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");f.wait_for_timeout(500)
    f.click('[data-tab=kasse]');f.wait_for_timeout(400);t=f.inner_text('#vKasse');ok('Crew sieht ihren Stand','Du gibst noch' in t,t[:60].replace('\n',' '));ok('Crew kann Einträge anderer nicht ändern',f.locator('[data-ked]').count()==0 and f.locator('.kex').count()==3)
    neu(f,'20','EUR','Museum',cat='spass',ohne=('Tom',));f.evaluate("document.querySelector('#kaDlg .box').scrollTop=0");f.screenshot(path=O+'kasse_dlg_390.png');f.click('#kaForm .ok');f.wait_for_timeout(500);own=[k for k,v in S.DB.items() if v.get('ti')=='Museum'];ok('eigener Eintrag gespeichert',len(own)==1 and S.DB[own[0]]['byUid'].startswith('anon'),own)
    f.locator('[data-ked]').first.click();f.wait_for_timeout(200);f.fill('#kaAmt','21');f.click('#kaForm .ok');f.wait_for_timeout(600);n2=[k for k,v in S.DB.items() if v.get('ti')=='Museum'];ok('Ändern ersetzt den eigenen Eintrag (passt zu den Regeln)',len(n2)==1 and n2!=own and S.DB[n2[0]]['amt']==21,n2)
    ok('nichts läuft aus dem Bild',f.evaluate('document.documentElement.scrollWidth<=innerWidth'));f.screenshot(path=O+'kasse_390_hell.png',full_page=True)
    f.locator('[data-kpaid]').first.click();f.wait_for_timeout(400);f.click('#cfOk',delay=1400);f.wait_for_timeout(1900);ok('Bezahlt gleicht aus',X("(kBal(P).get('Pauline'))",f)==0 or len(X('KST',f))<3,X("[...kBal(P)]",f))
    ok('Host sieht die Zahlung',any(v.get('k')=='pay' for v in S.DB.values()) and 'an' in h.inner_text('#vKasse'))
    # Umbenennen nimmt Ausgaben mit; Neuigkeiten nennen sie
    b0=X("kBal(P).get('Robin')");h.wait_for_timeout(300);X("renameIn(P,'Robin','Robby');P.crew=['Robby','Pauline','Tom'];save()");h.wait_for_timeout(500);ok('Umbenennen nimmt Ausgaben mit',X("kBal(P).get('Robby')")==b0 and not X("kBal(P).has('Robin')"),b0)
    ok('steht in „Neu seit …“',any('Museum' in x for x in X("newsOf(P,0).map(x=>x.txt)")))
    ok('Sicherung enthält die Kasse',X("cleanTrip(JSON.parse(JSON.stringify(P))).comments.filter(c=>c.t==='#exp').length")==X("expsOf(P).length"))
    b.close()
print(bad);srv.shutdown()
