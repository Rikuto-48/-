// ===== 大人向け日常系アニメ風キャラクター(v2・デザイン案) =====
// 単位:頭の高さ=100。足元が原点、+x が顔の向き(3/4)。左右反転で逆向き。
const NS="http://www.w3.org/2000/svg";
function el(tag,a,p,txt){const e=document.createElementNS(NS,tag);for(const k in a)e.setAttribute(k,a[k]);if(txt!==undefined)e.textContent=txt;if(p)p.appendChild(e);return e;}
let UID=0; const uid=()=>'u'+(UID++);
function hex2rgb(h){h=h.replace('#','');return [0,2,4].map(i=>parseInt(h.substr(i,2),16));}
function rgb2hex(r){return '#'+r.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('');}
// 影色:元の色に影の色(青紫寄り)を乗算
function shade(c,k,tint){ const a=hex2rgb(c), t=hex2rgb(tint||'#7d6f9e'); return rgb2hex(a.map((v,i)=>v*(1-k)+v*t[i]/255*k)); }
function lighten(c,k){ const a=hex2rgb(c); return rgb2hex(a.map(v=>v+(255-v)*k)); }

// スタイル(パターンごと)
let ST={line:'#3b2c2c', lw:2.2, sh:0.42, deep:0, grad:0.0, tint:'#7d6f9e'};
let SC=1; // 線の太さを一定にするための縮尺
const lw=m=>ST.lw*(m||1)/SC;

function path(g,d,fill,o){ return el('path',Object.assign({d:d,fill:fill||'none',stroke:ST.line,"stroke-width":lw(),"stroke-linejoin":'round',"stroke-linecap":'round'},o||{}),g); }
function flat(g,d,fill,o){ return el('path',Object.assign({d:d,fill:fill},o||{}),g); }
function stroke(g,d,w,col,o){ return el('path',Object.assign({d:d,fill:'none',stroke:col||ST.line,"stroke-width":lw(w),"stroke-linecap":'round',"stroke-linejoin":'round'},o||{}),g); }
// 形を塗って、その形の中にだけ影を描く(セル塗り+立体感)
function body(g,d,fill,shadows,o){
 const id=uid(); const cp=el('clipPath',{id:id},g); el('path',{d:d},cp);
 flat(g,d,fill);
 const sg=el('g',{"clip-path":`url(#${id})`},g);
 (shadows||[]).forEach(s=>{ const k=s.k===undefined?ST.sh:s.k*ST.sh/0.42; flat(sg,s.d,s.c||shade(fill,k,ST.tint),s.o?{opacity:s.o}:{}); });
 if(ST.grad>0){ const gid=uid(); const lg=el('linearGradient',{id:gid,x1:0,y1:0,x2:1,y2:0.3},g);
  el('stop',{offset:0,"stop-color":'#2a2050',"stop-opacity":ST.grad},lg); el('stop',{offset:0.55,"stop-color":'#2a2050',"stop-opacity":0},lg); el('stop',{offset:1,"stop-color":'#fff4d0',"stop-opacity":ST.grad*0.6},lg);
  el('path',{d:d,fill:`url(#${gid})`},sg); }
 path(g,d,'none',o);
 return sg;
}
// 手足:関節点と太さから、なめらかな筒の輪郭を作る(丸い棒をつながない)
function limbD(pts,ws){
 const L=[],R=[];
 for(let i=0;i<pts.length;i++){ const a=pts[Math.max(0,i-1)], b=pts[Math.min(pts.length-1,i+1)];
  let dx=b[0]-a[0], dy=b[1]-a[1]; const n=Math.hypot(dx,dy)||1; dx/=n; dy/=n; const w=ws[i]/2;
  L.push([pts[i][0]-dy*w, pts[i][1]+dx*w]); R.push([pts[i][0]+dy*w, pts[i][1]-dx*w]); }
 const f=p=>p[0].toFixed(1)+','+p[1].toFixed(1);
 let d='M'+f(L[0]);
 for(let i=1;i<L.length;i++){ const m=[(L[i-1][0]+L[i][0])/2,(L[i-1][1]+L[i][1])/2]; d+=` Q${f(L[i-1])} ${f(m)}`; } d+=` L${f(L[L.length-1])}`;
 d+=` L${f(R[R.length-1])}`;
 for(let i=R.length-2;i>=0;i--){ const m=[(R[i+1][0]+R[i][0])/2,(R[i+1][1]+R[i][1])/2]; d+=` Q${f(R[i+1])} ${f(m)}`; } d+=` L${f(R[0])} Z`;
 return {d,L,R};
}
// 手(手首が原点、+y が指先方向)
function hand(g,x,y,ang,kind,skin,mir){
 const h=el('g',{transform:`translate(${x},${y}) rotate(${ang-90}) scale(${(mir?-1:1)*1.3},1.3)`},g);
 const sk=shade(skin,0.5,ST.tint);
 if(kind==='open'){ // 手のひらを見せて挙げる
  const d='M-11,0 C-14,10 -15,18 -16,24 L-19,46 C-20,51 -14,52 -13,47 L-10,30 L-9,52 C-9,58 -2,58 -2,52 L-1,31 L2,53 C2,59 9,58 9,52 L8,30 L12,47 C13,52 19,51 18,46 L14,22 C16,16 20,10 26,6 C30,3 27,-2 22,0 C17,2 13,6 11,6 C10,3 10,0 10,0 Z';
  body(h,d,skin,[{d:'M-16,24 C-6,28 6,28 14,22 L13,30 C4,34 -6,34 -16,30 Z',k:0.3},{d:'M10,0 C12,10 14,18 14,22 L18,46 L22,46 L22,0 Z',k:0.5}]);
  stroke(h,'M-4,14 C-2,20 2,22 6,20',0.6,sk);
 } else if(kind==='thumb'){
  body(h,'M-12,0 C-15,12 -15,26 -12,36 C-8,44 8,44 12,36 C15,26 14,12 11,0 Z',skin,[{d:'M2,0 L14,0 L14,44 L2,44 Z',k:0.5}]);
  body(h,'M-12,24 C-22,30 -26,44 -22,58 C-20,64 -13,63 -13,56 L-12,40 Z',skin,[]);
  for(const yy of [14,24,33]) stroke(h,`M4,${yy} L12,${yy}`,0.6,sk);
 } else { // 力を抜いた手(横から)
  const d='M-10,0 C-13,12 -14,24 -12,32 C-10,40 -4,46 2,46 C8,46 11,42 10,36 C9,32 8,30 9,26 C12,22 13,12 11,0 Z';
  body(h,d,skin,[{d:'M2,0 L14,0 L14,26 C10,30 6,38 2,46 L-2,46 C4,40 6,30 4,20 Z',k:0.55}]);
  path(h,'M9,10 C16,16 17,24 13,30 C11,28 9,22 8,18',skin);
  stroke(h,'M-6,30 C-2,34 2,34 4,32',0.6,sk);
 }
 return h;
}
// 目(大人の目:アーモンド形、黒目の上がまぶたで少し隠れる)
function eye(g,cx,cy,w,h,mode,irisC,far,o){
 o=o||{}; const e=el('g',{transform:`translate(${cx},${cy})`},g); const s=far?1:-1; // s:目じりの向き(手前の目は左が目じり)
 const ow=s*w/2, iw=-s*w/2; // 目じりx, 目頭x
 if(mode==='closed'||mode==='smile'){ const dd=mode==='smile'?`M${iw},${h*.2} Q0,${-h*.9} ${ow},${h*.1}`:`M${iw},${-h*.05} Q0,${h*.6} ${ow},${h*0.0}`;
  stroke(e,dd,1.6); if(mode==='smile') stroke(e,`M${iw*0.6},${h*.9} Q0,${h*.55} ${ow*.7},${h*.85}`,0.6,shade('#e0a080',0.4)); return; }
 const op=mode==='half'?0.55:(mode==='wide'?1.25:1); const top=-h*op, bot=h*0.55;
 const shapeD=`M${iw},0 C${iw*0.5},${top*0.95} ${ow*0.4},${top*1.05} ${ow},${top*0.15} C${ow*0.7},${bot} ${iw*0.4},${bot*1.05} ${iw},0 Z`;
 const id=uid(); const cp=el('clipPath',{id:id},e); el('path',{d:shapeD},cp);
 flat(e,shapeD,'#fbf8f4'); const ig=el('g',{"clip-path":`url(#${id})`},e);
 const ir=h*0.95*(mode==='wide'?0.75:1), lx=(o.look||0.25)*w*0.2;
 el('ellipse',{cx:lx,cy:top*0.05+h*0.08,rx:ir*(far?0.8:0.9),ry:ir*1.02,fill:irisC},ig);
 el('ellipse',{cx:lx,cy:top*0.05-h*0.25,rx:ir*(far?0.8:0.9),ry:ir*0.6,fill:shade(irisC,0.6,'#201830')},ig);
 el('ellipse',{cx:lx,cy:top*0.05+h*0.12,rx:ir*0.42,ry:ir*0.5,fill:'#1c1418'},ig);
 el('path',{d:`M${iw},${top} L${ow},${top} L${ow},${top*0.4} C${ow*0.4},${top*0.55} ${iw*0.4},${top*0.5} ${iw},${top*0.2} Z`,fill:'#000',opacity:0.15},ig);
 el('circle',{cx:lx+ir*0.35,cy:-h*0.15,r:ir*0.22,fill:'#fff'},ig);
 // 上まぶた(太い線、目じり側を少し長く)
 const T=h*0.28;
 el('path',{d:`M${iw*1.04},${top*0.05} C${iw*0.5},${top*1.0} ${ow*0.4},${top*1.12} ${ow*1.12},${top*0.12} C${ow*0.5},${top*1.12-T} ${iw*0.5},${top*1.0-T*0.7} ${iw*1.04},${top*0.05} Z`,fill:ST.line},e);
 stroke(e,`M${iw*0.6},${bot*0.95} Q0,${bot*1.2} ${ow*0.85},${bot*0.5}`,0.55,shade('#c08870',0.3));
 if(o.lid) stroke(e,`M${iw*0.7},${top*1.55} C${iw*0.2},${top*1.95} ${ow*0.5},${top*1.95} ${ow*1.0},${top*1.2}`,0.6,o.lid); // 二重
}
function brow(g,x,y,len,th,ang,col,far){ const b=el('g',{transform:`translate(${x},${y}) rotate(${ang})`},g); const s=far?1:-1;
 el('path',{d:`M${-s*len*0.5},${th*0.4} C${-s*len*0.2},${-th*0.9} ${s*len*0.3},${-th*0.9} ${s*len*0.55},${th*0.2} C${s*len*0.3},${-th*0.1} ${-s*len*0.2},${th*0.1} ${-s*len*0.5},${th*1.1} Z`,fill:col},b); }
function mouth(g,x,y,kind,w,col){
 if(kind==='grin'){ // 豪快な笑い(歯が見える)
  const d=`M${x-w*0.55},${y-2} C${x-w*0.2},${y+1} ${x+w*0.3},${y} ${x+w*0.5},${y-4} C${x+w*0.45},${y+w*0.5} ${x-w*0.3},${y+w*0.6} ${x-w*0.55},${y-2} Z`;
  path(g,d,'#6e2a2e'); flat(g,`M${x-w*0.45},${y-1} C${x-w*0.1},${y+2} ${x+w*0.3},${y+1} ${x+w*0.45},${y-3} L${x+w*0.38},${y+w*0.12} C${x},${y+w*0.2} ${x-w*0.3},${y+w*0.15} ${x-w*0.42},${y+w*0.08} Z`,'#fff');
  flat(g,`M${x-w*0.25},${y+w*0.42} C${x},${y+w*0.3} ${x+w*0.2},${y+w*0.32} ${x+w*0.3},${y+w*0.38} C${x+w*0.1},${y+w*0.5} ${x-w*0.1},${y+w*0.5} ${x-w*0.25},${y+w*0.42} Z`,'#d9737a'); return; }
 if(kind==='talk'){ path(g,`M${x-w*0.4},${y} C${x-w*0.1},${y+1} ${x+w*0.2},${y} ${x+w*0.38},${y-2} C${x+w*0.3},${y+w*0.35} ${x-w*0.25},${y+w*0.38} ${x-w*0.4},${y} Z`,'#6e2a2e'); return; }
 if(kind==='smile'){ stroke(g,`M${x-w*0.5},${y-1} C${x-w*0.2},${y+4} ${x+w*0.25},${y+3} ${x+w*0.5},${y-3}`,1.0); return; }
 if(kind==='tired'){ stroke(g,`M${x-w*0.4},${y+1} C${x-w*0.1},${y-1} ${x+w*0.2},${y} ${x+w*0.4},${y+1}`,0.9); return; }
 stroke(g,`M${x-w*0.45},${y} C${x-w*0.15},${y+1.5} ${x+w*0.2},${y+1} ${x+w*0.45},${y-1}`,0.9);
}
