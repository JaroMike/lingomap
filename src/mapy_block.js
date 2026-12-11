const PAL={
 a:{n:'Naturalna',bg:'#f4f1e8',land:'#efeadc',park:'#c6e2ad',water:'#9ccbec',ww:'#8fc2e6',mw:'#f6b66e',mwc:'#e39a4c',pr:'#fff3c4',prc:'#e2c98a',bd:'#c9bfa8',lab:'#2f3a33',rl:'#5b5446'},
 b:{n:'Świeża zieleń',bg:'#f5f8f2',land:'#eef4ea',park:'#b7dfae',water:'#8cc8ea',ww:'#7fbfe6',mw:'#fcd27d',mwc:'#e8b04d',pr:'#ffffff',prc:'#c9d6cc',bd:'#b9c9bb',lab:'#24403a',rl:'#4a5d55'},
 c:{n:'Lawenda i zieleń',bg:'#f6f2fa',land:'#f1ecf7',park:'#cde7bf',water:'#a3cdf2',ww:'#93c3ee',mw:'#c6a6ea',mwc:'#a684d1',pr:'#ffffff',prc:'#d6c8ea',bd:'#c7b6e2',lab:'#3b2858',rl:'#5e4c7d'},
 d:{n:'Ciepła brzoskwinia',bg:'#fbf5ec',land:'#f7efe2',park:'#cde5b2',water:'#93c9ea',ww:'#86c0e6',mw:'#f5a88a',mwc:'#df8a6c',pr:'#ffe7c2',prc:'#ecc795',bd:'#d9c3a6',lab:'#4a3426',rl:'#6b5040'}};
const MQ=(location.search.match(/[?&]mapa=([a-d])/)||[])[1];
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
