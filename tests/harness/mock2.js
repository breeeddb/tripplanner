(function(){
const API='/__db';let cache={},subs=[];
const OWN='schmuel@example.com';
function who(){return window.firebase&&window.__u&&window.__u()}
function isOwner(){const u=who();return u&&u.email===OWN}
function coOk(tid){const u=who();if(!u||!u.email||!u.emailVerified)return false;const t=cache['trips/'+tid];const c=t&&t.cohosts||{};return u.email in c&&(c[u.email]===0||Date.now()<c[u.email])}
function host(tid){return isOwner()||coOk(tid)}
function member(tid){const u=who();return !!(u&&cache['trips/'+tid+'/members/'+u.uid])}
function canRead(path){const p=path.split('/');if(p[0]==='coidx'){const u=who();return isOwner()||(u&&u.email===p[1]&&u.emailVerified)}
  if(p[0]!=='trips')return true;if(p.length===1)return isOwner();const tid=p[1];if(p[2]==='secret')return host(tid);if(p[2]==='members'&&p.length===4){const u=who();return host(tid)||(u&&u.uid===p[3])}if(p[2]==='members')return host(tid);return host(tid)||member(tid)}
function canWriteMember(path,obj){const p=path.split('/');if(p[0]==='trips'&&p[2]==='members'&&p.length===4){const u=who();if(host(p[1]))return true;const sec=cache['trips/'+p[1]+'/secret/key'];return u&&u.uid===p[3]&&sec&&obj.k===sec.k}return true}
const DENY=()=>Object.assign(new Error('denied'),{code:'permission-denied'});
window.__denied=[];
async function poll(){try{const r=await fetch(API+'/all');cache=await r.json();for(const s of subs)s.check()}catch(e){}}
setInterval(poll,250);let READY=null;
function coll(path,f){f=f||(()=>true);return{where(k,o,v){return coll(path,x=>o==='!='?x[k]!==v:x[k]===v)},get(){return READY.then(()=>{if(!canRead(path))return Promise.reject(DENY());const pre=path+'/';return Promise.resolve({docs:Object.keys(cache).filter(k=>k.startsWith(pre)&&!k.slice(pre.length).includes('/')&&f(cache[k])).map(k=>({id:k.slice(pre.length),data:()=>JSON.parse(JSON.stringify(cache[k]))}))})})},onSnapshot(cb,err){let off=false;const sub={last:null,check(){if(!canRead(path)){if((sub.dn=(sub.dn||0)+1)<4)return;subs=subs.filter(x=>x!==sub);window.__denied.push(path);err&&err(DENY());return}sub.dn=0;const pre=path+'/',docs=Object.keys(cache).filter(k=>k.startsWith(pre)&&!k.slice(pre.length).includes('/')&&f(cache[k])).sort().map(k=>({id:k.slice(pre.length),data:()=>JSON.parse(JSON.stringify(cache[k]))}));const j=JSON.stringify(docs.map(d=>[d.id,d.data()]));if(j!==sub.last){sub.last=j;cb({docs,metadata:{hasPendingWrites:false}})}}};READY.then(()=>{if(off)return;if(!canRead(path)){window.__denied.push(path);err&&err(DENY());return}subs.push(sub);sub.check()});return()=>{off=true;subs=subs.filter(x=>x!==sub)}}}}
function doc(path){return{get(){return READY.then(()=>{if(!canRead(path))return Promise.reject(DENY());const v=cache[path];return{exists:v!==undefined,data:()=>v===undefined?undefined:JSON.parse(JSON.stringify(v))}})},set(obj){return READY.then(()=>{if(!canWriteMember(path,obj)){window.__denied.push('W '+path);return Promise.reject(DENY())}cache[path]=obj;subs.forEach(s=>s.check());return fetch(API+'/set',{method:'POST',body:JSON.stringify({path,obj})}).then(()=>{})})},delete(){delete cache[path];subs.forEach(s=>s.check());return fetch(API+'/del',{method:'POST',body:JSON.stringify({path})}).then(()=>{})},
  onSnapshot(cb,err){let off=false;const sub={last:undefined,check(){if(!canRead(path)){if((sub.dn=(sub.dn||0)+1)<4)return;subs=subs.filter(x=>x!==sub);window.__denied.push(path);err&&err(DENY());return}sub.dn=0;const v=cache[path],j=JSON.stringify(v===undefined?null:v);if(j!==sub.last){sub.last=j;cb({exists:v!==undefined,data:()=>v===undefined?undefined:JSON.parse(JSON.stringify(v))})}}};READY.then(()=>{if(off)return;if(!canRead(path)){window.__denied.push(path);err&&err(DENY());return}subs.push(sub);sub.check()});return()=>{off=true;subs=subs.filter(x=>x!==sub)}}}}
const ACC=JSON.parse(localStorage.getItem('mockacc')||'{}');const saveAcc=()=>localStorage.setItem('mockacc',JSON.stringify(ACC));
let user=null,ls=[];
function mk(e){const a=ACC[e];const u={uid:'u_'+e.replace(/\W/g,''),email:e,isAnonymous:false,emailVerified:e==='schmuel@example.com'||!!(a&&a.ver),
  sendEmailVerification(){window.__verifyMail=e;return Promise.resolve()},reload(){u.emailVerified=e==='schmuel@example.com'||!!(ACC[e]&&ACC[e].ver);return Promise.resolve()},getIdToken(){return Promise.resolve('t')}};return u}
const auth={onAuthStateChanged(cb){ls.push(cb);setTimeout(()=>cb(user),50)},signInAnonymously(){user={uid:'anon'+Math.random().toString(36).slice(2,8),isAnonymous:true};auth.currentUser=user;ls.forEach(f=>f(user));return Promise.resolve()},
 signInWithEmailAndPassword(e,p){e=e.toLowerCase();const ok=(e==='schmuel@example.com'&&p==='geheim')||(ACC[e]&&ACC[e].pw===p);if(!ok)return Promise.reject({code:'auth/invalid-credential'});user=mk(e);auth.currentUser=user;ls.forEach(f=>f(user));return Promise.resolve({user})},
 createUserWithEmailAndPassword(e,p){e=e.toLowerCase();if(ACC[e]||e==='schmuel@example.com')return Promise.reject({code:'auth/email-already-in-use'});ACC[e]={pw:p,ver:false};saveAcc();user=mk(e);auth.currentUser=user;setTimeout(()=>ls.forEach(f=>f(user)),0);return Promise.resolve({user})},
 sendPasswordResetEmail(){return Promise.resolve()},signOut(){user=null;auth.currentUser=null;return Promise.resolve()},currentUser:null};
window.__u=()=>user;window.__verify=e=>{ACC[e]=ACC[e]||{};ACC[e].ver=true;saveAcc()};
window.firebase={initializeApp(){},firestore:()=>({doc,collection:coll}),auth:()=>auth};
READY=poll();
})();
