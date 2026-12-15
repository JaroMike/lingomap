/* Lingomap – nowy wygląd: wydarzenia, polecane, tablica na żywo, mała mapa */
(function(){
'use strict';
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var EN=document.documentElement.lang==='en';
function J(id){var el=document.getElementById(id);if(!el)return null;try{return JSON.parse(el.textContent)}catch(e){return null}}
var ICON={
 fest:'M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7L12 3z',
 nye:'M8 3h8l-1 7a3 3 0 0 1-6 0L8 3zM12 13v7M8 21h8',
 kid:'M12 7a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM8 22l1.5-8M16 22l-1.5-8M6 10h12',
 school:'M3 9l9-5 9 5-9 5-9-5zM7 11v5c3 2 7 2 10 0v-5',
 music:'M9 18V5l12-2v13M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM21 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0z',
 pin:'M12 21s-7-6.5-7-12a7 7 0 1 1 14 0c0 5.5-7 12-7 12zM12 11.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z',
 post:'M4 5h16v11H8l-4 4V5zM8 9h8M8 12h5'
};
function svg(d,s){return '<svg width="'+(s||28)+'" height="'+(s||28)+'" viewBox="0 0 24 24" fill="none" stroke="#A9573A" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"></path></svg>'}

/* ---- W ten weekend ---- */
var box=document.getElementById('evlist'),EV=J('evdata');
if(box&&EV){
 var MN=EN?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']:['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru'];
 var DN=EN?['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']:['Niedziela','Poniedziałek','Wtorek','Środa','Czwartek','Piątek','Sobota'];
 var iso=function(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)};
 var now=new Date();now.setHours(0,0,0,0);var dow=now.getDay();
 var sat=new Date(now);sat.setDate(now.getDate()+((6-dow+7)%7));var sun=new Date(sat);sun.setDate(sat.getDate()+1);
 if(dow===0){sat=new Date(now);sun=new Date(now)}
 var B={today:[],tom:[],wknd:[],soon:[]};
 for(var i=0;i<45;i++){(function(i){var d=new Date(now);d.setDate(now.getDate()+i);var s=iso(d),wd=d.getDay()===0?7:d.getDay();
  EV.forEach(function(e){var hit=null;
   if(e.d&&e.d<=s&&e.e>=s)hit={tm:e.tm,x:''};
   (e.wk||[]).forEach(function(w){if(w.day===wd)hit={tm:w.tm,x:w.x}});
   if(!hit)return;var it={e:e,d:d,tm:hit.tm,x:hit.x,i:i};
   if(i===0)B.today.push(it);else if(i===1)B.tom.push(it);
   var wk=d>=sat&&d<=sun;
   if(wk)B.wknd.push(it);
   else if(i>1&&e.d&&!B.soon.some(function(z){return z.e===e}))B.soon.push(it);});})(i)}
 var tmin=function(t){var m=String(t||'').match(/(\d{1,2}):(\d{2})/);return m?(+m[1])*60+(+m[2]):9999};
 Object.keys(B).forEach(function(k){B[k].sort(function(a,b){return a.i-b.i||tmin(a.tm)-tmin(b.tm)})});
 var row=function(it){var e=it.e,th=e.img?'<img src="'+esc(e.img)+'" alt="" loading="lazy">':svg(ICON[e.ic]||ICON.pin);
  var when=DN[it.d.getDay()]+(it.tm?' · '+esc(it.tm):'');
  return '<a class="ev" href="'+esc(e.u)+'"><span class="dt"><b>'+it.d.getDate()+'</b><small>'+MN[it.d.getMonth()]+'</small></span><span class="th">'+th+'</span>'+
   '<span class="nm"><b>'+esc(e.n)+'</b><span>'+esc(e.t)+(it.x?' · '+esc(it.x)+' · <em class="wkly">'+(EN?'every week':'co tydzień')+'</em>':'')+'</span></span><span class="wh">'+when+'</span><span class="arr" aria-hidden="true">→</span></a>'};
 var tabs=document.querySelectorAll('.tabs button');
 var show=function(k){tabs.forEach(function(b){b.setAttribute('aria-selected',b.dataset.k===k)});
  var L=B[k].slice(0,7);
  box.innerHTML=L.length?L.map(row).join(''):'<p class="evnone">'+(EN?'Nothing on these days yet – check the other tabs or add an event.':'Na razie nic w tym terminie – sprawdź inne zakładki albo dodaj wydarzenie.')+'</p>'};
 tabs.forEach(function(b){if(!B[b.dataset.k].length)b.disabled=true;b.addEventListener('click',function(){show(b.dataset.k)})});
 var first=['wknd','today','tom','soon'].filter(function(k){return B[k].length})[0]||'wknd';
 show(first);
}

/* ---- Polecamy: wszystkie wyróżnione w jednej linii, losowa kolejność, przesuwają się same ---- */
var fb=document.getElementById('featgrid'),F=J('featdata');
if(fb&&F&&F.length){
 for(var a=F.length-1;a>0;a--){var b=Math.floor(Math.random()*(a+1)),t=F[a];F[a]=F[b];F[b]=t}
 fb.innerHTML=F.map(function(p){var tel=p.p?'<a class="ftel" href="tel:'+esc(p.p.replace(/[^0-9+]/g,''))+'">'+esc(p.p)+'</a>':'';
  return '<article class="fcard"><span class="fstar">★ '+(EN?'Featured':'Wyróżnione')+'</span><span class="fk">'+esc(p.k)+'</span><a class="fname" href="'+esc(p.u)+'"><b>'+esc(p.n)+'</b></a><p class="fs">'+esc(p.s)+'</p>'+
   '<p class="fa">'+esc(p.a)+(p.v?' · <span class="fok">'+(EN?'speaks Polish':'mówi po polsku')+'</span>':'')+'</p><span class="fbtm">'+tel+'<a class="fgo" href="'+esc(p.u)+'">'+(EN?'View':'Zobacz')+' →</a></span></article>'}).join('');
 var hold=false,lt=0;
 ['mouseenter','touchstart','focusin'].forEach(function(ev){fb.addEventListener(ev,function(){hold=true;lt=Date.now()},{passive:true})});
 ['mouseleave','touchend','focusout'].forEach(function(ev){fb.addEventListener(ev,function(){hold=false;lt=Date.now()},{passive:true})});
 if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))setInterval(function(){
  if(hold||Date.now()-lt<6000||document.hidden)return;
  var c=fb.querySelector('.fcard');if(!c)return;var step=c.offsetWidth+16;
  if(fb.scrollLeft+fb.clientWidth>=fb.scrollWidth-5)fb.scrollTo({left:0,behavior:'smooth'});else fb.scrollBy({left:step,behavior:'smooth'});
 },3500);
}

/* ---- Tablica: posty z arkusza Google na żywo ---- */
var pb=document.getElementById('postlist');
if(pb&&pb.dataset.csv){
 var csv=function(t){var r=[],row=[],f='',q=false;for(var i=0;i<t.length;i++){var c=t[i];if(q){if(c=='"'){if(t[i+1]=='"'){f+='"';i++}else q=false}else f+=c}else{if(c=='"')q=true;else if(c==','){row.push(f);f=''}else if(c=='\n'){row.push(f);r.push(row);row=[];f=''}else if(c!='\r')f+=c}}if(f||row.length){row.push(f);r.push(row)}return r};
 var img=function(u){var m=String(u||'').match(/[?&]id=([\w-]+)|\/d\/([\w-]+)/);return m?'https://drive.google.com/thumbnail?id='+(m[1]||m[2])+'&sz=w600':''};
 var safe=function(u){return /^https?:\/\//i.test(u||'')?u:''};
 fetch(pb.dataset.csv,{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){var rows=csv(t);if(rows.length<2)return;var h=rows[0];
  var today=new Date().toISOString().slice(0,10),lim=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
  var ps=rows.slice(1).map(function(r){var o={};h.forEach(function(k,i){o[k]=(r[i]||'').trim()});return o}).filter(function(o){if(!o.nazwa)return false;if(o.do)return o.do>=today;return !o.czas||o.czas>=lim}).reverse();
  if(!ps.length)return;
  var html=ps.slice(0,3).map(function(p){var im=img(p.zdjecie),v=safe(p.link);
   var acts=(p.telefon?'<a href="tel:'+esc(p.telefon.replace(/[^0-9+]/g,''))+'">'+(EN?'Call':'Zadzwoń')+'</a>':'')+(v?'<a href="'+esc(v)+'" target="_blank" rel="noopener">'+(EN?'View':'Zobacz')+' ↗</a>':'');
   return '<article class="post"><span class="pth">'+(im?'<img src="'+esc(im)+'" alt="" loading="lazy" referrerpolicy="no-referrer">':svg(ICON.post,34))+'</span><div><span class="pm">'+esc(p.miasto)+(p.do?(EN?' · valid until ':' · ważne do ')+esc(p.do.slice(8,10)+'.'+p.do.slice(5,7)):'')+'</span><h3>'+esc(p.nazwa)+'</h3><p>'+esc(p.tresc)+'</p>'+(acts?'<div class="pa">'+acts+'</div>':'')+(window.lmSend?window.lmSend(EN?'/en/board/':'/tablica/',p.nazwa,true,!EN):'')+'</div></article>'}).join('');
  pb.insertAdjacentHTML('afterbegin',html);
  var all=pb.querySelectorAll('.post');for(var i=4;i<all.length;i++)all[i].remove();
 }).catch(function(){});
}

/* ---- Mała mapa w łuku (styl jasny) ---- */
var mi=document.getElementById('mini'),PT=J('minidata');
if(mi&&PT){var miGo=function(){var l=document.createElement('link');l.rel='stylesheet';l.href='/assets/maplibre-gl.css';document.head.appendChild(l);window.lmLoad(['/assets/maplibre-gl.js']).then(function(){try{
 var C={bg:'#f7f7f5',land:'#f3f3f0',park:'#e7efe1',water:'#d3e4f1',road:'#ffffff',major:'#ffffff',mw:'#fbe7c0',casing:'#e2e2de',lab:'#4f5664',halo:'#ffffff'};
 var g=new maplibregl.Map({container:mi,style:'https://tiles.openfreemap.org/styles/liberty',center:[-74.13,40.86],zoom:10.4,interactive:false,attributionControl:false});
 var done=false,tune=function(){if(done)return;done=true;
  (g.getStyle().layers||[]).forEach(function(l){var id=l.id,sl=l['source-layer'];
   var P=function(a,v){try{g.setPaintProperty(id,a,v)}catch(e){}},V=function(v){try{g.setLayoutProperty(id,'visibility',v)}catch(e){}};
   if(sl==='poi'||sl==='housenumber'||sl==='aerodrome_label'||sl==='mountain_peak'||sl==='building'||/shield/.test(id)||l.type==='fill-extrusion')return V('none');
   if(l.type==='symbol'&&sl==='transportation_name')return V('none');
   if(l.type==='symbol'&&sl==='place'&&/village|hamlet|suburb|neighbourhood|other|isolated/.test(id))return V('none');
   if(l.type==='background')P('background-color',C.bg);
   if(l.type==='fill'){P('fill-pattern',undefined);P('fill-outline-color','rgba(0,0,0,0)');
    if(sl==='water')P('fill-color',C.water);else if(sl==='park'||/wood|grass|forest|park|scrub|wetland/.test(id))P('fill-color',C.park);else P('fill-color',C.land)}
   if(l.type==='line'){if(sl==='waterway')P('line-color',C.water);
    else if(sl==='transportation'){if(/minor|service|track|path|pedestrian|rail|transit|ferry/.test(id))return V('none');P('line-color',/casing/.test(id)?C.casing:(/motorway|trunk/.test(id)?C.mw:C.road))}
    else if(sl==='boundary')P('line-color',C.casing)}
   if(l.type==='symbol'){P('text-color',C.lab);P('text-halo-color',C.halo);P('text-halo-width',1.4);P('icon-opacity',0)}
  })};
 g.on('styledata',function(){if(g.isStyleLoaded())tune()});g.on('load',tune);
 PT.forEach(function(p){var e=document.createElement('div');e.className='mdot'+(p[2]?' f':'');new maplibregl.Marker({element:e}).setLngLat([p[0],p[1]]).addTo(g)});
}catch(e){}}).catch(function(){})};if('IntersectionObserver' in window){var mio=new IntersectionObserver(function(es){if(es.some(function(x){return x.isIntersecting})){mio.disconnect();miGo()}},{rootMargin:'200px'});mio.observe(mi)}else miGo()}

/* ---- Strona mapy: ?q= z wyszukiwarki ---- */
var q=document.getElementById('q'),m=location.search.match(/[?&]q=([^&]*)/);
if(q&&m&&q.closest('.side')){var v=decodeURIComponent(m[1].replace(/\+/g,' '));setTimeout(function(){q.value=v;q.dispatchEvent(new Event('input'))},50)}
})();
