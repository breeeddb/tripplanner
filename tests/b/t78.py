# Menüsymbole bewegen sich beim Drücken; das Textfeld bleibt bei offener Tastatur immer sichtbar
import os,sys
sys.path.insert(0,'.')
import srv as S
from playwright.sync_api import sync_playwright
srv=S.start(8879);B='http://127.0.0.1:8879/';bad=[];O=os.environ.get('OUT','out')+'/'
MOCK=open('mock.js').read()
# nachgebauter sichtbarer Bereich: kb(px) fährt die Tastatur aus
VV="""(()=>{const t=new EventTarget();let h=null,o=0;for(const[k,f]of Object.entries({height:()=>h===null?innerHeight:h,width:()=>innerWidth,offsetTop:()=>o,offsetLeft:()=>0,scale:()=>1,pageTop:()=>scrollY+o,pageLeft:()=>0}))Object.defineProperty(t,k,{get:f});Object.defineProperty(window,'visualViewport',{value:t,configurable:true});window.kb=(n,off)=>{h=n?innerHeight-n:null;o=off||0;t.dispatchEvent(new Event('resize'))}})()"""
SEE="""()=>{const a=document.activeElement,r=a.getBoundingClientRect(),V=visualViewport,T=V.offsetTop,B=T+V.height,y=Math.min(r.bottom-4,(r.top+r.bottom)/2),e=document.elementFromPoint(r.left+Math.min(20,r.width/2),y),e2=document.elementFromPoint(r.left+Math.min(20,r.width/2),r.top+5),e3=document.elementFromPoint(r.left+Math.min(20,r.width/2),r.bottom-5);return{id:a.id||a.placeholder||a.className,ok:r.top>=T-1&&r.bottom<=B+1&&[e,e2,e3].every(x=>x===a),top:Math.round(r.top),bottom:Math.round(r.bottom),B:Math.round(B),cov:[e,e2,e3].map(x=>x&&(x.id||x.className||x.tagName))}}"""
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
    for w,hh,kb in((390,780,330),(360,640,300),(820,1100,420)):
        S.DB.clear();h=b.new_context(viewport={'width':w,'height':hh},is_mobile=True,has_touch=True,device_scale_factor=1).new_page();h.on('pageerror',lambda e:bad.append(str(e)[:250]));h.add_init_script(VV);h.route('**/*',rt);h.goto(B+'host.html');h.wait_for_timeout(1500);X=lambda c:h.evaluate('c=>X(c)',c)
        # Anmeldung
        h.focus('#liPw');h.evaluate(f'kb({kb})');h.wait_for_timeout(600);r=h.evaluate(SEE);ok(f'{w}: Anmeldung',r['ok'],r);h.evaluate('kb(0)')
        h.fill('#liMail','schmuel@example.com');h.fill('#liPw','geheim');h.click('#liOk');h.wait_for_timeout(1500);h.click('[data-upload]');h.wait_for_timeout(800)
        X("openTrip('lofoten');P.crew=['Pauline','Tom','Mia','Robin'];P.kasse=true;P.start='2027-08-14';P.end='2027-08-28';P.splitOn=true;save()");h.wait_for_timeout(500)
        def feld(q,n):
            e=h.locator(q);h.evaluate("q=>{const e=document.querySelector(q);e.focus({preventScroll:true})}",q);h.evaluate(f'kb({kb})');h.wait_for_timeout(560);r=h.evaluate(SEE);v=r['ok']
            # wegscrollen und weitertippen: kommt zurück
            h.evaluate("()=>{for(let n=document.activeElement.parentElement;n;n=n.parentElement)if(/auto|scroll/.test(getComputedStyle(n).overflowY))n.scrollTop=n.scrollTop>40?0:9999;scrollTo(0,scrollY>200?0:99999)}");h.evaluate("()=>document.activeElement.dispatchEvent(new Event('input',{bubbles:true}))");h.wait_for_timeout(160);r2=h.evaluate(SEE)
            h.evaluate('document.activeElement.blur();kb(0)');h.wait_for_timeout(60)
            return None if v and r2['ok'] else (n,r if not v else r2)
        # alle Fenster, alle sichtbaren Textfelder
        op={'tripDlg':'openTripDlg(P)','dlg':"openForm({kind:'edit',src:P.stops[1]})",'brDlg':"openBrDlg(null,'in',me)"};F=[];N=0
        for i in h.evaluate("[...document.querySelectorAll('.dlg')].map(d=>d.id).filter(i=>i!=='phDlg')"):
            X(op.get(i,f"dlgOn('{i}')"));h.wait_for_timeout(520)
            if i=='nameDlg':h.evaluate("document.getElementById('nameForm').style.display='grid'")
            m=h.evaluate("i=>[...document.querySelectorAll('#'+i+' :is(input,textarea)')].filter(e=>e.offsetParent&&!e.readOnly&&!['checkbox','radio','file','range','date','time'].includes(e.type)).map((e,k)=>{e.dataset.tt=i+k;return i+k})",i)
            for k in m:
                N+=1;z=feld(f'[data-tt={k}]',k)
                if z:F.append(z)
            h.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");h.wait_for_timeout(330)
        ok(f'{w}: {N} Textfelder in Fenstern bleiben sichtbar',N>35 and not F,F[:4])
        # Felder auf der Seite und Kommentar in der Detailkarte
        F=[]
        for tab,q in(('notes','#nText'),('notes','#nTitle'),('pack','#pText'),('pack','#pNote')):
            h.click(f'#tabs [data-tab={tab}]');h.wait_for_timeout(250)
            X("pDirty=true;pExp(true)") if tab=='pack' else None;h.evaluate("q=>{for(let n=document.querySelector(q);n;n=n.parentElement){if(n.hidden)n.hidden=false;if(n.tagName==='DETAILS')n.open=true;if(getComputedStyle(n).display==='none')n.style.display='block'}}",q);h.wait_for_timeout(350);z=feld(q,q)
            if z:F.append(z)
        X("openSheet(P.stops[1].id)");h.wait_for_timeout(600);z=feld('#cIn','Kommentar')
        if z:F.append(z)
        X('closeSheet()');ok(f'{w}: Notizen, Packliste, Kommentar',not F,F[:3])
        # selbst weggescrollt: bleibt so, bis man weitertippt
        X("openTripDlg(P)");h.wait_for_timeout(520);h.focus('#tName');h.evaluate(f'kb({kb})');h.wait_for_timeout(900);h.evaluate("document.querySelector('#tripDlg .box').scrollTop=400;visualViewport.dispatchEvent(new Event('scroll'))");h.wait_for_timeout(600);s=h.evaluate("document.querySelector('#tripDlg .box').scrollTop");ok(f'{w}: eigenes Scrollen wird nicht zurückgezogen',s>150,s);h.evaluate('document.activeElement.blur();kb(0)');h.evaluate("document.querySelectorAll('.dlg.show').forEach(d=>d.classList.remove('show'))");h.wait_for_timeout(450);ok(f'{w}: Tastatur zu, alles normal',not h.evaluate("document.documentElement.classList.contains('kbd')"))
        if w!=390:h.context.close();continue
        # Symbole
        h.evaluate("scrollTo(0,0)");h.locator('#tabs').scroll_into_view_if_needed();c=h.context.new_cdp_session(h)
        for t in['info','route','pack','kasse','notes','meals','crew']:
            q=h.locator(f'#tabs [data-tab={t}]').bounding_box();P={'x':q['x']+q['width']/2,'y':q['y']+q['height']/2};c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[P]});h.wait_for_timeout(50);a=h.evaluate("t=>{const A=[...document.querySelectorAll('#tabs [data-tab='+t+'] .ti *')].flatMap(e=>e.getAnimations());return[A.length,Math.max(0,...A.map(x=>x.effect.getComputedTiming().endTime))]}",t)
            c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});h.wait_for_timeout(160);m=h.evaluate("t=>[...document.querySelectorAll('#tabs [data-tab='+t+'] .ti *')].flatMap(e=>e.getAnimations()).filter(x=>x.playState==='running').length",t)
            h.wait_for_timeout(1000);z=h.evaluate("t=>{const b=document.querySelector('#tabs [data-tab='+t+']');return[b.classList.contains('tia'),b.classList.contains('on'),[...b.querySelectorAll('.ti *')].flatMap(e=>e.getAnimations()).length,[...b.querySelectorAll('.x')].every(e=>getComputedStyle(e).opacity==='0')]}",t)
            ok(f'{t}: startet beim Drücken, läuft nach dem Loslassen weiter, endet sauber',a[0]>=2 and 400<a[1]<=850 and m>=1 and z==[False,True,0,True],(a,m,z))
        h.context.close()
    h=b.new_context(viewport={'width':390,'height':780},reduced_motion='reduce').new_page();h.close();b.close()
print(bad);srv.shutdown()
