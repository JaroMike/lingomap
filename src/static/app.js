window.lmLoad=function(srcs){return srcs.reduce(function(p,s){return p.then(function(){return new Promise(function(ok,no){if(document.querySelector('script[data-src="'+s+'"]'))return ok();var x=document.createElement('script');x.src=s;x.dataset.src=s;x.onload=ok;x.onerror=no;document.head.appendChild(x)})})},Promise.resolve())};
function leadBold(t){var m=[' – ',' - ','. '];for(var k=0;k<m.length;k++){var i=t.indexOf(m[k]);if(i>0&&i<=70)return '<b>'+t.slice(0,i)+'</b>'+t.slice(i)}return t}
(()=>{
'use strict';
if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}));
// „Wyślij znajomej”
window.lmSend=function(url,text,small,pl){var full=/^http/.test(url)?url:location.origin+url,m=encodeURIComponent(text+' 👉 '+full),E=function(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
 return '<div class="snd'+(small?' sm':'')+'" data-url="'+E(full)+'" data-t="'+E(text)+'"><p class="sndh">'+(pl?(small?'Wyślij znajomej:':'Znasz kogoś, komu się przyda? Wyślij 💌'):(small?'Send to a friend:':'Know someone who\'d find this useful? Send it 💌'))+'</p><div class="sndb">'+
 '<a class="wa" href="https://wa.me/?text='+m+'" target="_blank" rel="noopener">WhatsApp</a><a class="sms" href="sms:?&amp;body='+m+'">SMS</a>'+
 '<a class="msg" href="fb-messenger://share/?link='+encodeURIComponent(full)+'"'+(window.lmTouch?'':' hidden')+'>Messenger</a>'+
 '<button type="button" class="js-copy" data-done="'+(pl?'Skopiowano ✓':'Copied ✓')+'">'+(pl?'Kopiuj link':'Copy link')+'</button><button type="button" class="js-share"'+(navigator.share?'':' hidden')+'>'+(pl?'Więcej…':'More…')+'</button></div></div>'};
window.lmTouch=(navigator.maxTouchPoints||0)>0&&matchMedia('(pointer:coarse)').matches;
const sndInit=()=>document.querySelectorAll('.snd').forEach(b=>{if(window.lmTouch){const m=b.querySelector('.msg');if(m)m.hidden=false}if(navigator.share){const s=b.querySelector('.js-share');if(s)s.hidden=false}});
sndInit();window.lmSndInit=sndInit;
document.addEventListener('click',ev=>{const t=ev.target.closest&&ev.target.closest('.snd .js-copy,.snd .js-share');if(!t)return;const b=t.closest('.snd'),url=b.dataset.url,title=b.dataset.t;
 if(t.classList.contains('js-share')){navigator.share&&navigator.share({title,text:title,url}).catch(()=>{});return}
 const done=()=>{const o=t.textContent;t.textContent=t.dataset.done;setTimeout(()=>t.textContent=o,2000)};
 if(navigator.clipboard)navigator.clipboard.writeText(url).then(done).catch(()=>{});});
const el=document.getElementById('map');if(!el)return;
const css=h=>{if(document.querySelector('link[href="'+h+'"]'))return;const l=document.createElement('link');l.rel='stylesheet';l.href=h;document.head.appendChild(l)};
const go=()=>{css('/assets/leaflet.css');css('/assets/maplibre-gl.css');window.lmLoad(['/assets/leaflet.js','/assets/maplibre-gl.js','/assets/leaflet-maplibre-gl.js']).then(mapInit).catch(()=>{})};
if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>{if(es.some(x=>x.isIntersecting)){io.disconnect();go()}},{rootMargin:'300px'});io.observe(el)}else go();
function mapInit(){
const pinSvg=c=>`<svg class="pin" viewBox="0 0 28 36" aria-hidden="true"><path d="M14 35C6 24 2 18 2 13a12 12 0 1 1 24 0c0 5-4 11-12 22z" fill="${c}" stroke="#8c6a35" stroke-width="1.6"/><circle cx="14" cy="13" r="4.5" fill="#fff"/></svg>`;
const icon=c=>L.divIcon({className:'',html:pinSvg(c),iconSize:[28,36],iconAnchor:[14,35],popupAnchor:[0,-30]});
const dot=c=>L.divIcon({className:'',html:pinSvg(c).replace('class="pin"','class="pin sm"'),iconSize:[15,19],iconAnchor:[7.5,18],popupAnchor:[0,-16]});
const map=L.map(el,{scrollWheelZoom:false,zoomControl:true,maxZoom:19});
// podkład: mapa wektorowa OpenFreeMap (tylko główne ulice, ciemniejsze nazwy miast); awaryjnie zwykła mapa OSM
let osmOn=false;const osm=()=>{if(osmOn)return;osmOn=true;L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map)};
const webgl=(()=>{try{const c=document.createElement('canvas');return !!(c.getContext('webgl2')||c.getContext('webgl'))}catch(e){return false}})();
const PAL={
 a:{n:'Naturalna',bg:'#f4f1e8',land:'#efeadc',park:'#c6e2ad',water:'#9ccbec',ww:'#8fc2e6',mw:'#f6b66e',mwc:'#e39a4c',pr:'#fff3c4',prc:'#e2c98a',bd:'#c9bfa8',lab:'#2f3a33',rl:'#5b5446'},
 b:{n:'Świeża zieleń',bg:'#f5f8f2',land:'#eef4ea',park:'#b7dfae',water:'#8cc8ea',ww:'#7fbfe6',mw:'#fcd27d',mwc:'#e8b04d',pr:'#ffffff',prc:'#c9d6cc',bd:'#b9c9bb',lab:'#24403a',rl:'#4a5d55'},
 c:{n:'Lawenda i zieleń',bg:'#f6f2fa',land:'#f1ecf7',park:'#cde7bf',water:'#a3cdf2',ww:'#93c3ee',mw:'#c6a6ea',mwc:'#a684d1',pr:'#ffffff',prc:'#d6c8ea',bd:'#c7b6e2',lab:'#3b2858',rl:'#5e4c7d'},
 j:{n:'Jasna',bg:'#f7f7f5',land:'#f3f3f0',park:'#e7efe1',water:'#d3e4f1',ww:'#c6dbec',mw:'#fbe7c0',mwc:'#ecd3a2',pr:'#ffffff',prc:'#e2e2de',bd:'#d8d8d3',lab:'#4f5664',rl:'#6b7180'},
 d:{n:'Ciepła brzoskwinia',bg:'#fbf5ec',land:'#f7efe2',park:'#cde5b2',water:'#93c9ea',ww:'#86c0e6',mw:'#f5a88a',mwc:'#df8a6c',pr:'#ffe7c2',prc:'#ecc795',bd:'#d9c3a6',lab:'#4a3426',rl:'#6b5040'}};
const MQ=(location.search.match(/[?&]mapa=([a-dj])/)||[])[1];
const PK=MQ||document.documentElement.dataset.mapa||'a';
const tune=(g,key)=>{const C=PAL[key||PK]||PAL.a;try{(g.getStyle().layers||[]).forEach(l=>{const sl=l['source-layer'],id=l.id;
  const hide=()=>g.setLayoutProperty(id,'visibility','none');
  if(sl==='building'||sl==='aeroway'||sl==='housenumber'||sl==='poi'||sl==='aerodrome_label'||sl==='mountain_peak')return hide();
  if(sl==='landuse'&&/residential|suburb|neighbourhood|commercial|industrial|retail|railway|cemetery|hospital|school|stadium|pitch|track/.test(id))return hide();
  if(sl==='transportation'&&/minor|service|track|path|pedestrian|rail|transit|ferry|aerialway|pier|secondary|tertiary|link|bridge-(?!motorway|major|trunk|primary)|tunnel-(?!motorway|major|trunk|primary)/.test(id))return hide();
  if(l.type==='symbol'&&sl==='transportation_name'&&!/major|motorway|trunk|primary/.test(id))return hide();
  if(l.type==='symbol'&&/shield/.test(id))return hide();
  if(l.type==='symbol'&&sl==='place'&&/village|hamlet|suburb|neighbourhood|other|isolated/.test(id))return hide();
  const P=(k,v)=>{try{g.setPaintProperty(id,k,v)}catch(e){}};
  if(l.type==='background')P('background-color',C.bg);
  if(l.type==='fill'){P('fill-pattern',undefined);
   if(sl==='water')P('fill-color',C.water);
   else if(sl==='park'||(sl==='landcover'&&/wood|grass|park|forest|scrub|wetland/.test(id))||/park|wood|grass/.test(id))P('fill-color',C.park);
   else P('fill-color',C.land);
   P('fill-outline-color','rgba(0,0,0,0)')}
  if(l.type==='line'){
   if(sl==='waterway')P('line-color',C.ww);
   else if(sl==='transportation'){const cs=/casing/.test(id);P('line-color',/motorway|trunk/.test(id)?(cs?C.mwc:C.mw):(cs?C.prc:C.pr))}
   else if(sl==='boundary')P('line-color',C.bd)}
  if(l.type==='symbol'&&sl==='place'){P('text-color',C.lab);P('text-halo-color','#ffffff');P('text-halo-width',1.6)}
  if(l.type==='symbol'&&(sl==='transportation_name'||sl==='water_name')){P('text-color',C.rl);P('text-halo-color','#ffffff')}
 });const ce=document.querySelector('.leaflet-container');if(ce)ce.style.background=C.bg}catch(e){}};
const DBG=/[?&]debug=1/.test(location.search);const dbg=m=>{if(!DBG)return;let b=document.getElementById('dbg');if(!b){b=document.createElement('pre');b.id='dbg';b.style.cssText='position:fixed;bottom:0;left:0;right:0;max-height:40vh;overflow:auto;background:#222;color:#0f0;font:12px monospace;padding:8px;z-index:9999;margin:0';document.body.appendChild(b)}b.textContent+=m+'\n'};
dbg('webgl='+webgl+' L.maplibreGL='+!!L.maplibreGL+' maplibregl='+!!window.maplibregl);
if(webgl&&L.maplibreGL&&window.maplibregl){try{
  const gl=L.maplibreGL({style:'https://tiles.openfreemap.org/styles/liberty',attribution:'<a href="https://openfreemap.org" target="_blank">OpenFreeMap</a> &copy; <a href="https://www.openmaptiles.org/" target="_blank">OpenMapTiles</a> &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a>'}).addTo(map);
  let ok=false;
  const fail=why=>{dbg('FAIL: '+why);if(ok||osmOn)return;try{map.removeLayer(gl)}catch(e){}el.classList.add('nogl');osm()};
  map.whenReady(()=>{const g=gl.getMaplibreMap&&gl.getMaplibreMap();dbg('glmap='+!!g);if(!g){fail('no glmap');return}
   const done=()=>{if(ok)return;ok=true;dbg('style loaded, layers='+(g.getStyle().layers||[]).length);tune(g)};
   if(g.isStyleLoaded&&g.isStyleLoaded())done();
   g.on('style.load',done);g.on('load',done);
   g.on('error',e=>dbg('maplibre error: '+(e&&e.error&&e.error.message||e&&e.message||e)))});
  setTimeout(()=>{if(!ok)fail('timeout 15s')},15000);
 }catch(e){dbg('exception: '+(e&&e.message));el.classList.add('nogl');osm()}}else{dbg('fallback: no webgl/lib');osm()}
map.on('focus',()=>map.scrollWheelZoom.enable());
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
if(el.dataset.lat){const ll=[+el.dataset.lat,+el.dataset.lng];map.setView(ll,15);L.marker(ll,{icon:icon(el.dataset.c)}).addTo(map);return}
const D=JSON.parse(document.getElementById('data').textContent),U=JSON.parse(document.getElementById('ui').textContent);
const grp=L.layerGroup();
grp.addTo(map);
const mk={};D.forEach(d=>{mk[d.id]=L.marker([d.lat,d.lng],{icon:d.f?icon(PK==='j'?'#A9573A':'#d4a640'):dot(U.cats[d.k].c),title:d.n,zIndexOffset:d.f?1000:0}).bindPopup(`<b>${esc(d.n)}</b><br>${esc(d.s)}<br>${esc(d.a)}, ${esc(d.t)}<br><a href="${d.u}">${U.L==='pl'?'Szczegóły':'Details'} →</a>`);grp.addLayer(mk[d.id]);
 mk[d.id].on('click',()=>{const c=document.querySelector(`.card[data-id="${d.id}"]`);if(c){if(c.hidden&&small()){lim=99999;apply(true)}document.querySelectorAll('.card.on').forEach(x=>x.classList.remove('on'));c.classList.add('on');if(window.innerWidth>=960)c.scrollIntoView({behavior:'smooth',block:'center'})}})});
const fit=ids=>{let ll=ids.map(i=>mk[i].getLatLng());const nr=ll.filter(p=>p.lat>38&&p.lng>-80);if(nr.length)ll=nr;if(ll.length)map.fitBounds(L.latLngBounds(ll),{padding:[30,30],maxZoom:15})};
// wybór startowy: okolice Clifton/Wallington, jeśli to strona główna
if(el.classList.contains('multi'))fit(D.map(d=>d.id));
else fit(D.filter(d=>d.lat>40.83&&d.lat<40.92&&d.lng>-74.2).map(d=>d.id));
const q=document.getElementById('q');if(!q)return;
let cat='all',town='all',only=false,txt='';
const chips=document.getElementById('chips'),sel=document.getElementById('town');
chips.innerHTML=[['all',U.all,null]].concat(Object.keys(U.cats).filter(k=>D.some(d=>d.k===k)).map(k=>[k,U.cats[k].n,U.cats[k].c])).map(([k,n,c])=>`<button class="chip" data-k="${k}" aria-pressed="${k==='all'}">${c?`<span class="dot" style="background:${c}"></span>`:''}${esc(n)}</button>`).join('');
sel.innerHTML=`<option value="all">${esc(U.allTowns)}</option>`+[...new Set(D.map(d=>d.t))].sort().map(t=>`<option>${esc(t)}</option>`).join('');
const plural=n=>U.L==='pl'?(n===1?U.one:(n%10>1&&n%10<5&&!(n%100>11&&n%100<15))?U.few:U.many).replace(/^\d+/,n):(n===1?U.one:U.many).replace(/^\d+/,n);
// telefon: pokazuj listę po 20, przycisk „Pokaż więcej”
const STEP=20,more=document.getElementById('more'),small=()=>window.innerWidth<960;let lim=STEP;
function apply(keep){if(!keep)lim=STEP;let n=0;const vis=[];D.forEach(d=>{const ok=(cat==='all'||d.k===cat)&&(town==='all'||d.t===town)&&(!only||d.v)&&(!txt||(d.n+' '+d.s+' '+d.a+' '+d.t).toLowerCase().includes(txt));
  const c=document.querySelector(`.card[data-id="${d.id}"]`);if(ok)n++;if(c)c.hidden=!ok||(small()&&n>lim);if(ok){vis.push(d.id);if(!grp.hasLayer(mk[d.id]))grp.addLayer(mk[d.id])}else grp.removeLayer(mk[d.id])});
 if(more){const left=n-lim;more.hidden=!(small()&&left>0);if(!more.hidden)more.textContent=(U.L==='pl'?'Pokaż więcej':'Show more')+' ('+left+')'}
 document.getElementById('count').textContent=plural(n);return vis}
if(more)more.addEventListener('click',()=>{lim+=STEP;apply(true)});
chips.addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b)return;cat=b.dataset.k;chips.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===b));fit(apply())});
sel.addEventListener('change',()=>{town=sel.value;fit(apply())});
document.getElementById('only').addEventListener('change',e=>{only=e.target.checked;apply()});
q.addEventListener('input',()=>{txt=q.value.trim().toLowerCase();apply()});
document.getElementById('list').addEventListener('mouseover',e=>{const c=e.target.closest('.card');if(c&&mk[c.dataset.id]&&window.innerWidth>=960&&(!grp.getVisibleParent||grp.getVisibleParent(mk[c.dataset.id])===mk[c.dataset.id]))mk[c.dataset.id].openPopup()});
apply();
}
})();

/* karuzela tablicy (v6) */
(function(){document.querySelectorAll('[data-carousel]').forEach(function(c){var tr=c.querySelector('.track');if(!tr)return;
function step(d){var s=tr.querySelector('.slide');var w=s?s.getBoundingClientRect().width+14:300;var max=tr.scrollWidth-tr.clientWidth;var n=tr.scrollLeft+d*w;if(n>max+5)n=0;if(n<-5)n=max;tr.scrollTo({left:n,behavior:'smooth'});}
c.querySelector('.prev')&&c.querySelector('.prev').addEventListener('click',function(){step(-1)});
c.querySelector('.next')&&c.querySelector('.next').addEventListener('click',function(){step(1)});
var paused=false;['mouseenter','touchstart','focusin'].forEach(function(ev){c.addEventListener(ev,function(){paused=true},{passive:true})});
c.addEventListener('mouseleave',function(){paused=false});
if(!window.matchMedia||!matchMedia('(prefers-reduced-motion: reduce)').matches){setInterval(function(){if(!paused&&!document.hidden)step(1)},5000);}
});})();

/* posty na żywo z arkusza Google (v8) */
(function(){
function csv(t){var r=[],row=[],f='',q=false;for(var i=0;i<t.length;i++){var c=t[i];if(q){if(c=='"'){if(t[i+1]=='"'){f+='"';i++}else q=false}else f+=c}else{if(c=='"')q=true;else if(c==','){row.push(f);f=''}else if(c=='\n'){row.push(f);r.push(row);row=[];f=''}else if(c!='\r')f+=c}}if(f||row.length){row.push(f);r.push(row)}return r}
function esc(s){return String(s||'').replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function img(u){var m=String(u||'').match(/[?&]id=([\w-]+)|\/d\/([\w-]+)/);return m?'https://drive.google.com/thumbnail?id='+(m[1]||m[2])+'&sz=w1000':''}
function safe(u){return /^https?:\/\//i.test(u||'')?u:''}
function card(p,cls,L){var pl=L!=='en';var im=img(p.zdjecie),vid=safe(p.link);
var media=im?'<img src="'+esc(im)+'" alt="'+esc(p.nazwa)+'" loading="lazy" referrerpolicy="no-referrer">':(vid?'<a class="vidbox" href="'+esc(vid)+'" target="_blank" rel="noopener"><span>▶</span></a>':'');
var acts='';if(p.telefon)acts+='<a class="btn" href="tel:'+esc(p.telefon.replace(/[^0-9+]/g,''))+'">'+(pl?'Zadzwoń':'Call')+'</a>';
if(vid)acts+='<a class="btn" href="'+esc(vid)+'" target="_blank" rel="noopener">'+(pl?'Zobacz ↗':'View ↗')+'</a>';
var until=p.do?'<span class="until">'+(pl?'ważne do ':'valid until ')+esc(p.do.slice(8,10)+'.'+p.do.slice(5,7))+'</span>':'';
return '<article class="'+cls+'">'+media+'<div class="pbody"><h3>'+esc(p.nazwa)+'</h3><div class="meta">'+esc(p.miasto)+' '+until+'</div><p>'+esc(p.tresc)+'</p><div class="acts">'+acts+'</div>'+window.lmSend(L==='en'?'/en/board/':'/tablica/',p.nazwa,true,L!=='en')+'</div></article>'}
document.querySelectorAll('[data-live]').forEach(function(box){var url=box.getAttribute('data-csv');if(!url)return;
fetch(url,{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){var rows=csv(t);if(rows.length<2)return;var h=rows[0];
var today=new Date().toISOString().slice(0,10);var lim=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
var ps=rows.slice(1).map(function(r){var o={};h.forEach(function(k,i){o[k]=(r[i]||'').trim()});return o}).filter(function(o){if(!o.nazwa)return false;if(o.do)return o.do>=today;return !o.czas||o.czas>=lim}).reverse();
if(!ps.length)return;var cls=box.getAttribute('data-live'),L=box.getAttribute('data-l');
box.insertAdjacentHTML('afterbegin',ps.slice(0,20).map(function(p){return card(p,cls,L)}).join(''));
if(box.classList.contains('track'))box.scrollLeft=0;}).catch(function(){});});
})();

/* licznik kliknięć + newsletter (v9) */
(function(){
var CF='https://docs.google.com/forms/d/e/1FAIpQLSfLHe8nrcCZDJHard-ZFOiMEyQUWWDfueymn4vlm7NcjVCSJg/formResponse';
var NF='https://docs.google.com/forms/d/e/1FAIpQLSfGOB3rdVBQkRT3bLhigavP-1h5UiLwGKF1wCmYI_ciwE7KYQ/formResponse';
function send(url,data){var b=new URLSearchParams(data);try{if(navigator.sendBeacon&&navigator.sendBeacon(url,b))return}catch(e){}try{fetch(url,{method:'POST',mode:'no-cors',body:b,keepalive:true})}catch(e){}}
document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href]');if(!a)return;
var box=a.closest('[data-id],[data-pid]');if(!box)return;var id=box.getAttribute('data-id')||box.getAttribute('data-pid');
var h=a.getAttribute('href')||'',act='';
if(h.indexOf('tel:')===0)act='telefon';else if(/google\.[a-z.]+\/maps|maps\.google/.test(h))act='mapa';
else if(/instagram\.com/.test(h))act='instagram';else if(/facebook\.com/.test(h))act='facebook';
else if(/wa\.me|^sms:|fb-messenger/.test(h))act='wyslij';
else if(/^https?:/.test(h)&&h.indexOf(location.host)<0)act='strona';
if(act)send(CF,{'entry.535114890':id,'entry.106406192':act});},true);
var KF='https://docs.google.com/forms/d/e/1FAIpQLSeKnaOwNO7aGLM1ptBGNPbl5Kgwt2hcWnAJOjvet9ZzyT6aBg/formResponse';
document.querySelectorAll('.cform').forEach(function(f){f.addEventListener('submit',function(ev){ev.preventDefault();var q=function(n){return f.querySelector('[name='+n+']').value.trim()};
if(q('hp')){f.innerHTML='<p class="nlok">'+f.getAttribute('data-ok')+'</p>';return}if(!q('m')||!q('e'))return;
send(KF,{'entry.758321976':q('n'),'entry.335746922':q('e'),'entry.250023461':q('m'),'entry.1989436681':location.pathname});f.innerHTML='<p class="nlok">'+f.getAttribute('data-ok')+'</p>';});});
document.querySelectorAll('.nlform').forEach(function(f){f.addEventListener('submit',function(ev){ev.preventDefault();var v=f.querySelector('input').value.trim();if(!v)return;
send(NF,{'entry.1259993646':v});f.innerHTML='<p class="nlok">'+f.getAttribute('data-ok')+'</p>';});});
})();

/* Dziś / Jutro / W ten weekend (v17) */
(function(){
var box=document.getElementById('when'),src=document.getElementById('whendata');if(!box||!src)return;
var L=box.getAttribute('data-l'),pl=L!=='en',EV=[];try{EV=JSON.parse(src.textContent)}catch(e){return}
function iso(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
function esc(s){return String(s||'').replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var now=new Date();now.setHours(0,0,0,0);
var days=[];for(var i=0;i<45;i++){var d=new Date(now);d.setDate(now.getDate()+i);days.push(d)}
var DN=pl?['niedz.','pon.','wt.','śr.','czw.','pt.','sob.']:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
var MN=pl?['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru']:['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
var dow=now.getDay(),toSat=(6-dow+7)%7,sat=new Date(now);sat.setDate(now.getDate()+toSat);var sun=new Date(sat);sun.setDate(sat.getDate()+1);
if(dow===0){sat=new Date(now);sun=new Date(now)}
var B={today:[],tom:[],wknd:[],soon:[]};
days.forEach(function(d,i){var s=iso(d),wd=d.getDay()===0?7:d.getDay();
 EV.forEach(function(e){var hit=null;
  if(e.d&&e.d<=s&&e.e>=s)hit={tm:e.tm,x:''};
  e.wk.forEach(function(w){if(w.day===wd)hit={tm:w.tm,x:w.x}});
  if(!hit)return;var it={e:e,d:d,tm:hit.tm,x:hit.x,i:i};
  if(i===0)B.today.push(it);else if(i===1)B.tom.push(it);
  else if(d>=sat&&d<=sun)B.wknd.push(it);
  else if(i<=30&&e.d&&!B.soon.some(function(z){return z.e===e}))B.soon.push(it);});});
// tygodniowe zajęcia nie zapychają „Wkrótce”
var T=pl?{today:'Dziś',tom:'Jutro',wknd:'W ten weekend',soon:'Wkrótce',none:'Na razie nic – zajrzyj niedługo albo dodaj wydarzenie.'}:{today:'Today',tom:'Tomorrow',wknd:'This weekend',soon:'Coming up',none:'Nothing yet – check back soon or add an event.'};
function item(it){var e=it.e;return '<a class="witem" href="'+e.u+'" style="--c:'+e.c+'"><span class="wd">'+DN[it.d.getDay()]+' '+it.d.getDate()+' '+MN[it.d.getMonth()]+(it.tm?' · '+esc(it.tm):'')+'</span><b>'+esc(e.n)+'</b><small>'+esc(e.k)+' · '+esc(e.t)+(it.x?' · '+esc(it.x):'')+'</small></a>'}
function tmin(t){var m=String(t||'').match(/(\d{1,2}):(\d{2})/);return m?(+m[1])*60+(+m[2]):9999}
var html='';['today','tom','wknd','soon'].forEach(function(k){if(!B[k].length)return;B[k].sort(function(a,b){return a.i-b.i||tmin(a.tm)-tmin(b.tm)});html+='<div class="wcol"><h3>'+T[k]+'</h3>'+B[k].slice(0,6).map(item).join('')+'</div>'});
box.innerHTML=html||'<p class="small">'+T.none+'</p>';
})();

/* Gwiazdki (v17): ocena 1–5, jedna na przeglądarkę; średnia z opublikowanej zakładki arkusza */
(function(){
var RATE_CSV='https://docs.google.com/spreadsheets/d/e/2PACX-1vSClM_7C4Xxb0L64exCmi_SOhO-EY1OeXAuFbjvzM389jvOi9CATJV0BYd9YeboUPfx5N2gYFiLrsbJ/pub?gid=2142906403&single=true&output=csv';
var CF='https://docs.google.com/forms/d/e/1FAIpQLSfLHe8nrcCZDJHard-ZFOiMEyQUWWDfueymn4vlm7NcjVCSJg/formResponse';
document.querySelectorAll('.rate').forEach(function(box){
var id=box.getAttribute('data-rid'),pl=box.getAttribute('data-l')!=='en',key='lm_rate_'+id,mine=0;
try{mine=+localStorage.getItem(key)||0}catch(e){}
var bs=box.querySelectorAll('.rstars button'),avg=box.querySelector('.ravg');
function paint(v){bs.forEach(function(b){b.classList.toggle('on',+b.getAttribute('data-v')<=v)})}
paint(mine);
bs.forEach(function(b){b.addEventListener('mouseenter',function(){if(!mine)paint(+b.getAttribute('data-v'))});
b.addEventListener('mouseleave',function(){paint(mine)});
b.addEventListener('click',function(){if(mine)return;mine=+b.getAttribute('data-v');paint(mine);
try{localStorage.setItem(key,String(mine))}catch(e){}
var d=new URLSearchParams({'entry.535114890':id,'entry.106406192':'ocena-'+mine});
try{fetch(CF,{method:'POST',mode:'no-cors',body:d})}catch(e){}
avg.textContent=pl?'Dziękujemy za ocenę!':'Thanks for rating!';box.classList.add('done')})});
if(mine){box.classList.add('done')}
if(RATE_CSV)fetch(RATE_CSV,{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){var s=0,n=0;
t.split('\n').forEach(function(l){var c=l.split(',');if(c[0]&&c[0].replace(/"/g,'')===id){var m=(c[1]||'').match(/ocena-([1-5])/);if(m){s+=+m[1];n++}}});
if(n&&!avg.textContent)avg.textContent=(s/n).toFixed(1).replace('.',pl?',':'.')+' ★ ('+n+(pl?(n===1?' ocena':n<5?' oceny':' ocen'):(n===1?' rating':' ratings'))+')';}).catch(function(){});
});})();
