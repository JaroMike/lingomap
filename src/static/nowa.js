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
function svg(d,s){return '<svg width="'+(s||28)+'" height="'+(s||28)+'" viewBox="0 0 24 24" fill="none" stroke="#C5152F" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"></path></svg>'}

/* ---- Wydarzenia i tablica: jedna lista wg dat, ogłoszenia bez daty na końcu (Magda, 16.12) ---- */
var box=document.getElementById('evlist'),EV=J('evdata'),NT=J('notedata')||[];
if(box&&EV){
 var MN=EN?['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']:['sty','lut','mar','kwi','maj','cze','lip','sie','wrz','paź','lis','gru'];
 var DN=EN?['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']:['Niedziela','Poniedziałek','Wtorek','Środa','Czwartek','Piątek','Sobota'];
 var iso=function(d){return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)};
 var now=new Date();now.setHours(0,0,0,0);var today=iso(now);
 var WKD=/^(poniedziałek|wtorek|środa|czwartek|piątek|sobota|niedziela|monday|tuesday|wednesday|thursday|friday|saturday|sunday)/i;
 var tmin=function(t){var m=String(t||'').match(/(\d{1,2}):(\d{2})/);return m?(+m[1])*60+(+m[2]):9999};
 var same=function(a,b){a=a.toLowerCase();b=b.toLowerCase();return a.indexOf(b.slice(0,18))>=0||b.indexOf(a.slice(0,18))>=0};
 var dated=[],notes=[];
 EV.forEach(function(e){if(e.d&&e.e>=today)dated.push({e:e,s:e.d>today?e.d:today,tm:e.tm})});
 var addNote=function(x){
  if(EV.some(function(e){return e.d&&same(e.n,x.n)})||dated.concat(notes).some(function(z){return same(z.e.n,x.n)}))return;
  if(x.ev&&x.until&&x.until>=today)dated.push({e:x,s:x.until,tm:'',post:1});else notes.push({e:x,post:1});
 };
 NT.forEach(addNote);
 var thumb=function(e,ic){return e.img?'<img src="'+esc(e.img)+'" alt="" loading="lazy" referrerpolicy="no-referrer">':svg(ic)};
 var ext=function(u){return /^https?:/i.test(u)?' target="_blank" rel="noopener"':''};
 var row=function(it){var e=it.e,p=it.s.split('-'),d=new Date(+p[0],+p[1]-1,+p[2]);
  return '<a class="ev" href="'+esc(e.u)+'"'+ext(e.u)+'><span class="dt"><b>'+d.getDate()+'</b><small>'+MN[d.getMonth()]+'</small></span><span class="th">'+thumb(e,ICON[e.ic]||(it.post?ICON.post:ICON.pin))+'</span>'+
   '<span class="nm"><b>'+esc(e.n)+'</b><span>'+esc(e.t)+'</span></span><span class="wh">'+DN[d.getDay()]+(it.tm?' · '+esc(it.tm):'')+'</span><span class="arr" aria-hidden="true">→</span></a>'};
 var nrow=function(it){var e=it.e,u=e.until?(EN?'valid until ':'ważne do ')+e.until.slice(8,10)+'.'+e.until.slice(5,7):'';
  return '<a class="ev note" href="'+esc(e.u)+'"'+ext(e.u)+'><span class="dt"><small class="tb">'+(EN?'Board':'Tablica')+'</small></span><span class="th">'+thumb(e,ICON.post)+'</span>'+
   '<span class="nm"><b>'+esc(e.n)+'</b><span>'+esc(e.t)+'</span><span class="nx">'+esc(e.x)+'</span></span><span class="wh">'+esc(u)+'</span><span class="arr" aria-hidden="true">→</span></a>'};
 var draw=function(){
  dated.sort(function(a,b){return a.s<b.s?-1:a.s>b.s?1:tmin(a.tm)-tmin(b.tm)});
  var h=dated.slice(0,10).map(row).join('')+notes.slice(0,4).map(nrow).join('');
  box.innerHTML=h||'<p class="evnone">'+(EN?'Nothing coming up yet – add an event or a post.':'Na razie nic nowego – dodaj wydarzenie albo post.')+'</p>'};
 draw();
 /* posty z arkusza Google na żywo */
 if(box.dataset.csv){
  var csv=function(t){var r=[],row=[],f='',q=false;for(var i=0;i<t.length;i++){var c=t[i];if(q){if(c=='"'){if(t[i+1]=='"'){f+='"';i++}else q=false}else f+=c}else{if(c=='"')q=true;else if(c==','){row.push(f);f=''}else if(c=='\n'){row.push(f);r.push(row);row=[];f=''}else if(c!='\r')f+=c}}if(f||row.length){row.push(f);r.push(row)}return r};
  var img=function(u){var m=String(u||'').match(/[?&]id=([\w-]+)|\/d\/([\w-]+)/);return m?'https://drive.google.com/thumbnail?id='+(m[1]||m[2])+'&sz=w600':''};
  var safe=function(u){return /^https?:\/\//i.test(u||'')?u:''};
  fetch(box.dataset.csv,{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){var rows=csv(t);if(rows.length<2)return;var h=rows[0];
   var lim=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
   rows.slice(1).map(function(r){var o={};h.forEach(function(k,i){o[k]=(r[i]||'').trim()});return o}).filter(function(o){if(!o.nazwa)return false;if(o.do)return o.do>=today;return !o.czas||o.czas>=lim}).reverse()
    .forEach(function(o){addNote({n:o.nazwa,t:o.miasto,x:o.tresc,u:safe(o.link)||box.dataset.board,img:img(o.zdjecie),until:o.do,ev:WKD.test(o.tresc)})});
   draw();
  }).catch(function(){});
 }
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

/* ---- Market: produkty na żywo z arkusza + filtry kategorii (16.12.2026) ---- */
(function(){
'use strict';
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function csv(t){var r=[],row=[],f='',q=false;for(var i=0;i<t.length;i++){var c=t[i];if(q){if(c=='"'){if(t[i+1]=='"'){f+='"';i++}else q=false}else f+=c}else{if(c=='"')q=true;else if(c==','){row.push(f);f=''}else if(c=='\n'){row.push(f);r.push(row);row=[];f=''}else if(c!='\r')f+=c}}if(f||row.length){row.push(f);r.push(row)}return r}
function drive(u){var m=String(u||'').match(/[?&]id=([\w-]+)|\/d\/([\w-]+)/);return m?'https://drive.google.com/thumbnail?id='+(m[1]||m[2])+'&sz=w1000':''}
function safe(u){u=String(u||'').trim();if(/^https?:\/\//i.test(u))return u;if(/^(www\.|instagram\.com|facebook\.com|m\.me)/i.test(u))return 'https://'+u;if(/^@[\w.]+$/.test(u))return 'https://www.instagram.com/'+u.slice(1)+'/';return ''}
var BAG='<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#C5152F" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8h12l-1 12H7L6 8zM9 8V6a3 3 0 0 1 6 0v2"></path></svg>';
function chips(){var bar=document.getElementById('mchips'),grid=document.getElementById('mgrid');if(!bar||!grid)return;
 var have={};grid.querySelectorAll('.mcard[data-k]').forEach(function(c){have[c.getAttribute('data-k')]=1});
 var n=0;bar.querySelectorAll('button[data-k]').forEach(function(b){var k=b.getAttribute('data-k');if(k){b.hidden=!have[k];if(have[k])n++}});
 bar.hidden=n<2;
 if(bar._on)return;bar._on=1;
 bar.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;var k=b.getAttribute('data-k');
  bar.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b)});
  grid.querySelectorAll('.mcard[data-k]').forEach(function(c){c.hidden=!!k&&c.getAttribute('data-k')!==k})})}
document.querySelectorAll('[data-market]').forEach(function(box){
 var L=box.getAttribute('data-l'),pl=L!=='en',mx=+(box.getAttribute('data-max')||0),cats=[],sellers={};
 try{cats=JSON.parse(box.getAttribute('data-cats'));sellers=JSON.parse(box.getAttribute('data-sellers'))}catch(e){}
 var kat=function(v){v=String(v||'').toLowerCase();for(var i=0;i<cats.length;i++){if(v.indexOf(cats[i][2].toLowerCase())===0||v.indexOf(cats[i][3].toLowerCase())>=0)return cats[i]}return cats[cats.length-1]||['other','']};
 var card=function(p){var c=kat(p.kategoria),im=drive(p.zdjecie),ln=safe(p.link),who=[p.sprzedajaca,p.miasto].filter(Boolean).join(' · ');
  var price=p.cena?(/[$a-z]/i.test(p.cena)?p.cena:'$'+p.cena):'';
  var acts='';if(p.telefon)acts+='<a class="btn" href="tel:'+esc(p.telefon.replace(/[^0-9+]/g,''))+'">'+(pl?'Zadzwoń':'Call')+'</a>';
  if(ln)acts+='<a class="btn" href="'+esc(ln)+'" target="_blank" rel="noopener">'+(pl?'Napisz ↗':'Message ↗')+'</a>';
  var su=sellers[String(p.sprzedajaca||'').trim().toLowerCase()];if(su)acts+='<a class="btn ghost" href="'+esc(su)+'">'+(pl?'O sprzedającej →':'About the seller →')+'</a>';
  return '<article class="mcard" data-k="'+esc(c[0])+'"><span class="mimg">'+(im?'<img src="'+esc(im)+'" alt="'+esc(p.nazwa)+'" loading="lazy" referrerpolicy="no-referrer">':BAG)+(price?'<b class="price">'+esc(price)+'</b>':'')+'</span>'+
   '<div class="mbody"><span class="mk">'+esc(c[1])+'</span><h3>'+esc(p.nazwa)+'</h3><p class="ms">'+esc(who)+'</p><p>'+esc(p.opis)+'</p><div class="acts">'+acts+'</div></div></article>'};
 chips();
 var url=box.getAttribute('data-csv');if(!url)return;
 fetch(url,{cache:'no-store'}).then(function(r){return r.text()}).then(function(t){var rows=csv(t);if(rows.length<2)return;var h=rows[0];
  var today=new Date().toISOString().slice(0,10),lim=new Date(Date.now()-30*864e5).toISOString().slice(0,10);
  var ps=rows.slice(1).map(function(r){var o={};h.forEach(function(k,i){o[k.trim()]=(r[i]||'').trim()});return o}).filter(function(o){if(!o.nazwa)return false;if(o.do)return o.do>=today;return !o.czas||o.czas>=lim}).reverse();
  if(!ps.length)return;
  box.insertAdjacentHTML('afterbegin',ps.slice(0,mx||60).map(card).join(''));
  if(mx){var all=box.querySelectorAll('.mcard');for(var i=mx;i<all.length;i++)all[i].remove()}
  var w=box.closest('[data-mwrap]');if(w)w.hidden=false;
  chips();
 }).catch(function(){});
});
})();
