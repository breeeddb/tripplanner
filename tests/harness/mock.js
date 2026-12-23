(function(){
const API='/__db';let cache={},subs=[];
async function poll(){try{const r=await fetch(API+'/all');cache=await r.json();for(const s of subs)s.check()}catch(e){}}
setInterval(poll,250);
function coll(path,f){f=f||(()=>true);return{where(k,o,v){return coll(path,x=>o==='!='?x[k]!==v:x[k]===v)},get(){const pre=path+'/';return Promise.resolve({docs:Object.keys(cache).filter(k=>k.startsWith(pre)&&!k.slice(pre.length).includes('/')&&f(cache[k])).map(k=>({id:k.slice(pre.length),data:()=>JSON.parse(JSON.stringify(cache[k]))}))})},onSnapshot(cb){const sub={last:null,check(){const pre=path+'/',docs=Object.keys(cache).filter(k=>k.startsWith(pre)&&!k.slice(pre.length).includes('/')&&f(cache[k])).sort().map(k=>({id:k.slice(pre.length),data:()=>JSON.parse(JSON.stringify(cache[k]))}));const j=JSON.stringify(docs.map(d=>[d.id,d.data()]));if(j!==sub.last){sub.last=j;cb({docs,metadata:{hasPendingWrites:false}})}}};subs.push(sub);sub.check();return()=>{subs=subs.filter(x=>x!==sub)}}}}
function doc(path){return{get(){const v=cache[path];return Promise.resolve({exists:v!==undefined,data:()=>v===undefined?undefined:JSON.parse(JSON.stringify(v))})},set(obj){cache[path]=obj;subs.forEach(s=>s.check());return fetch(API+'/set',{method:'POST',body:JSON.stringify({path,obj})}).then(()=>{})},delete(){delete cache[path];subs.forEach(s=>s.check());return fetch(API+'/del',{method:'POST',body:JSON.stringify({path})}).then(()=>{})},
  onSnapshot(cb){const sub={last:undefined,check(){const v=cache[path],j=JSON.stringify(v===undefined?null:v);if(j!==sub.last){sub.last=j;cb({exists:v!==undefined,data:()=>v===undefined?undefined:JSON.parse(JSON.stringify(v))})}}};subs.push(sub);sub.check();return()=>{subs=subs.filter(x=>x!==sub)}}}}
const ACC=JSON.parse(localStorage.getItem('mockacc')||'{}');const saveAcc=()=>localStorage.setItem('mockacc',JSON.stringify(ACC));
let user=null,ls=[];
function mk(e){const a=ACC[e];const u={uid:'u_'+e.replace(/\W/g,''),email:e,isAnonymous:false,emailVerified:e==='schmuel@example.com'||!!(a&&a.ver),
  sendEmailVerification(){window.__verifyMail=e;return Promise.resolve()},reload(){u.emailVerified=e==='schmuel@example.com'||!!(ACC[e]&&ACC[e].ver);return Promise.resolve()},getIdToken(){return Promise.resolve('t')}};return u}
const auth={onAuthStateChanged(cb){ls.push(cb);setTimeout(()=>cb(user),50)},signInAnonymously(){user={uid:'anon'+Math.random().toString(36).slice(2,8),isAnonymous:true};auth.currentUser=user;ls.forEach(f=>f(user));return Promise.resolve()},
 signInWithEmailAndPassword(e,p){e=e.toLowerCase();const ok=(e==='schmuel@example.com'&&p==='geheim')||(ACC[e]&&ACC[e].pw===p);if(!ok)return Promise.reject({code:'auth/invalid-credential'});user=mk(e);auth.currentUser=user;ls.forEach(f=>f(user));return Promise.resolve({user})},
 createUserWithEmailAndPassword(e,p){e=e.toLowerCase();if(ACC[e]||e==='schmuel@example.com')return Promise.reject({code:'auth/email-already-in-use'});ACC[e]={pw:p,ver:false};saveAcc();user=mk(e);auth.currentUser=user;setTimeout(()=>ls.forEach(f=>f(user)),0);return Promise.resolve({user})},
 sendPasswordResetEmail(){return Promise.resolve()},signOut(){user=null;auth.currentUser=null;return Promise.resolve()},currentUser:null};
window.__verify=e=>{ACC[e]=ACC[e]||{};ACC[e].ver=true;saveAcc()};
window.firebase={initializeApp(){},firestore:()=>({doc,collection:coll}),auth:()=>auth};
poll();
})();
