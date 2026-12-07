// ===== 体・頭・服(大人の頭身)=====
// spec: kind('oji'|'waka'), n(頭身), sw(肩幅の半分), eh(目の高さ), ew(目の幅の倍率), face{}, col{}, extra
// pose: {dir, x, y, s, expr, armN:{type}, armF:{type}, look}
function layout(spec){ const H=spec.n*100, Y0=-H;
 const y={top:Y0, chin:Y0+100, sh:Y0+130, chest:Y0+100+(H-100)*0.17, waist:Y0+100+(H-100)*0.33, crotch:-H*0.49, knee:-H*0.26};
 y.crotch=-H*0.475; y.knee=-H*0.25; y.hem=spec.kind==='waka'?y.crotch+18:y.crotch-4; y.wrist=y.crotch+8; y.elbow=(y.sh+y.wrist)/2-6; return y; }
function armPose(spec,Y,side,type){ // side:-1 手前(左)、+1 奥(右)
 const sw=spec.sw, sx=side<0?-sw+12:sw*0.8-18, sy=Y.sh+22;
 if(type==='raise'){ return [[sx,sy],[sx-62,sy-70],[sx-56,sy-160]]; }
 if(type==='bag') return [[sx,sy],[sx-14,Y.elbow],[sx-6,Y.wrist-6]];
 if(type==='chest') return [[sx,sy],[sx-8,Y.elbow],[sx+60,Y.elbow-30]];
 if(type==='thumb') return [[sx,sy],[sx-20,Y.elbow+10],[sx+40,Y.elbow-70]];
 return side<0?[[sx,sy],[sx-16,Y.elbow],[sx-6,Y.wrist]]:[[sx,sy],[sx+6,Y.elbow],[sx+2,Y.wrist]];
}
function drawArm(g,pts0,ws0,cloth,skin,handKind,cuff){
 const pts=[[pts0[0][0]+4,pts0[0][1]-16]].concat(pts0), ws=[ws0[0]*0.75].concat(ws0);
 const {d}=limbD(pts,ws); body(g,d,cloth,[{d:limbD(pts.map(p=>[p[0]+ws0[0]*0.34,p[1]+2]),ws.map(w=>w*0.38)).d,k:0.85}]);
 // ひじのしわ
 const e=pts[2]; stroke(g,`M${e[0]-ws[1]*0.3},${e[1]-4} q4,6 10,4`,0.7,shade(cloth,0.6,ST.tint));
 if(cuff){ const w=pts[3], v=[w[0]-pts[2][0],w[1]-pts[2][1]], n=Math.hypot(v[0],v[1]); const c=[w[0]-v[0]/n*6,w[1]-v[1]/n*6];
  stroke(g,`M${c[0]-v[1]/n*ws[2]*0.5},${c[1]+v[0]/n*ws[2]*0.5} L${c[0]+v[1]/n*ws[2]*0.5},${c[1]-v[0]/n*ws[2]*0.5}`,0.8,shade(cloth,0.7,ST.tint)); }
 const w=pts[3], a=Math.atan2(w[1]-pts[2][1],w[0]-pts[2][0])*180/Math.PI;
 hand(g,w[0],w[1],a,handKind,skin,false);
}
function face(H,spec,expr,look){
 const F=spec.face, sk=spec.col.skin, oji=spec.kind==='oji';
 const d=`M4,-54 C-26,-56 ${F.back},-38 ${F.back},-8 C${F.back},8 ${F.back+5},18 ${F.jawX-2},${F.jawY-6} C${F.jawX+2},${F.jawY+10} ${F.chinX-22},${F.chinY} ${F.chinX},${F.chinY} C${F.chinX+F.chinW*0.6},${F.chinY} ${F.chinX+F.chinW},${F.chinY-3} ${F.chinX+F.chinW+2},${F.chinY-9} C${F.cheekX-6},34 ${F.cheekX-1},22 ${F.cheekX},10 C${F.cheekX+1},2 ${F.cheekX+2},-6 ${F.cheekX},-14 C${F.cheekX-2},-38 30,-54 4,-54 Z`;
 // 耳
 body(H,'M-38,-4 C-50,-8 -54,10 -48,20 C-44,26 -38,24 -36,20 Z',sk,[{d:'M-46,4 C-48,12 -44,18 -40,18 L-40,4 Z',k:0.8}]);
 stroke(H,'M-44,4 C-46,10 -44,14 -41,15',0.6,shade(sk,0.6,ST.tint));
 const sg=body(H,d,sk,[
  {d:`M${F.jawX-10},${F.jawY-2} C${F.jawX-4},${F.jawY+10} ${F.chinX-20},${F.chinY+2} ${F.chinX-2},${F.chinY+2} L${F.chinX-2},${F.chinY-2} C${F.chinX-18},${F.chinY-2} ${F.jawX+2},${F.jawY+6} ${F.jawX-4},${F.jawY-4} Z`,k:0.3},
  oji?{d:'M-60,-60 L70,-60 L70,-22 C30,-17 -10,-15 -60,-9 Z',k:0.5}:{d:'M-60,-60 L60,-60 L52,-24 L46,-8 L38,-24 L30,-6 L22,-26 L10,-12 L4,-28 L-8,-16 L-14,-28 L-22,-14 L-28,-10 L-60,-10 Z',k:0.45}, // 前髪・帽子の下の影
  {d:`M29,23 C31,26 34,26 36,24 L35,27 C33,29 30,28 29,26 Z`,k:0.6}]); // 鼻の下
 el('ellipse',{cx:-8,cy:20,rx:11,ry:4.5,fill:'#f08f80',opacity:expr==='grin'?0.3:0.15},sg); 
 const wl=shade(sk,0.5,ST.tint);
 if(oji){
  stroke(H,'M-21,2 l-7,-3 M-21,6 l-8,1 M-20,10 l-6,4',0.6,wl);
  stroke(H,'M-15,13 C-9,16 -2,16 3,13 M19,13 C23,15 27,15 30,13',0.55,wl);
  stroke(H,`M32,25 C28,${expr==='grin'?30:31} 24,${expr==='grin'?35:37} ${expr==='grin'?15:17},${expr==='grin'?40:42}`,0.7,wl);
  stroke(H,'M-26,22 C-24,30 -21,35 -16,39',0.5,wl);
  if(spec.stubble){ for(let i=0;i<34;i++){ const t=i/34, x=-28+t*50+((i*7)%5), y=34+Math.sin(t*3)*8+((i*3)%6); el('circle',{cx:x,cy:y,r:0.6,fill:wl,opacity:0.45},H); } }
 } else if(expr==='tired'||spec.bags){ stroke(H,'M-15,13 C-9,16 -2,16 3,13 M19,13 C23,15 27,15 30,12',0.5,wl); }
 const eh=spec.eh, ew=spec.ew||1, ic=spec.col.iris;
 let m='open', bAng=0, bUp=0;
 if(expr==='grin'){ m='smile'; bUp=-3; bAng=-5; }
 if(expr==='tired'){ m='half'; bAng=9; bUp=1; }
 if(expr==='surprise'){ m='wide'; bUp=-5; }
 if(expr==='blink') m='closed';
 eye(H,-5,3,24*ew,eh,m,ic,false,{look:look,lid:shade(sk,0.45,ST.tint)});
 eye(H,25,3,16*ew,eh*0.95,m,ic,true,{look:look});
 const bc=spec.col.brow;
 brow(H,-6,-11+bUp,27,spec.browTh,-bAng,bc,false); brow(H,26,-11+bUp,17,spec.browTh*0.9,bAng,bc,true);
 stroke(H,'M33,13 C35,18 37,21 35,23 C34,24 32,24 31,23',0.8,shade(sk,0.6,ST.tint));
 const mk=expr==='grin'?'grin':(expr==='tired'?'tired':(expr==='talk'?'talk':(expr==='smile'?'smile':'n')));
 mouth(H,22,36,mk,oji?22:17);
 return d;
}

function hairWaka(H,spec){ const c=spec.col.hair, hi=lighten(c,0.22);
 const d='M-34,30 C-48,22 -56,6 -56,-18 C-56,-42 -42,-60 -18,-68 C6,-74 30,-68 42,-54 C50,-44 52,-36 50,-28 L42,-34 L46,-14 L34,-30 L28,-12 L20,-32 L8,-18 L2,-34 L-10,-22 L-14,-34 L-22,-20 L-26,-14 L-28,6 L-32,2 L-36,-6 C-38,-6 -40,-4 -40,-2 L-42,22 Z';
 const sg=body(H,d,c,[{d:'M-70,-30 C-58,0 -48,20 -34,34 L-70,40 Z',k:0.7}]);
 for(const [x0,y0,x1,y1] of [[-36,-50,-20,-58],[-14,-60,6,-63],[12,-62,28,-58]]) flat(sg,`M${x0},${y0} Q${(x0+x1)/2},${Math.min(y0,y1)-6} ${x1},${y1} Q${(x0+x1)/2},${Math.min(y0,y1)-1} ${x0},${y0} Z`,hi,{opacity:0.85});
 flat(sg,'M-48,-30 C-46,-38 -42,-44 -36,-48 C-40,-40 -42,-34 -42,-26 Z',hi,{opacity:0.7});
 stroke(H,'M-20,-58 C-14,-46 -10,-36 -12,-24 M6,-62 C14,-50 16,-40 12,-26 M28,-56 C34,-46 36,-38 34,-28 M-44,-20 C-42,-6 -40,6 -38,14',0.55,shade(c,0.7));
}

function capOji(H,spec){ const c=spec.col.cap, g=spec.col.gray, gs=shade(g,0.45,ST.tint);
 // 白髪まじりの短髪(帽子の下:後ろ・もみあげ)
 body(H,'M-50,-20 C-57,-4 -56,10 -50,22 L-47,16 L-45,24 L-42,14 L-39,20 L-38,6 C-40,-2 -40,-10 -38,-18 Z',g,[{d:'M-60,6 L-44,28 L-60,30 Z',k:0.45}],{"stroke-width":lw(0.7)});
 body(H,'M-31,-20 C-30,-8 -28,2 -27,10 L-30,6 L-32,11 C-34,0 -35,-10 -35,-18 Z',g,[],{"stroke-width":lw(0.7)});
 stroke(H,'M-50,-6 l3,16 M-45,-10 l2,14 M-29,-10 l1,10',0.5,gs);
 const crown='M-52,-16 C-56,-44 -34,-64 0,-64 C32,-64 50,-50 47,-26 C24,-31 -22,-27 -52,-16 Z';
 const sg=body(H,crown,c,[{d:'M-70,-80 L-30,-80 C-44,-56 -48,-30 -46,-12 L-70,-8 Z',k:0.75},{d:'M-60,-22 C-20,-32 20,-36 60,-30 L60,-20 L-60,-8 Z',k:0.45}]);
 flat(sg,'M-12,-60 C6,-66 26,-60 34,-48 C20,-55 4,-57 -12,-55 Z','#fff',{opacity:0.22});
 stroke(H,'M0,-64 C-8,-52 -12,-38 -14,-26 M0,-64 C16,-54 24,-42 26,-31',0.6,shade(c,0.6,ST.tint));
 el('ellipse',{cx:0,cy:-64,rx:4,ry:2.5,fill:c,stroke:ST.line,"stroke-width":lw(0.8)},H);
 body(H,'M18,-31 C40,-35 60,-29 74,-18 C76,-14 72,-12 66,-13 C54,-18 38,-21 20,-20 Z',c,[{d:'M20,-22 C40,-22 56,-18 68,-13 L76,-10 L20,-10 Z',k:0.85}]);
}

function torsoWaka(g,spec,Y){ const sw=spec.sw, c=spec.col, cx=10;
 const nl=[-18,Y.chin+12], nr=[16,Y.chin+14];
 const d=`M${nl} C-40,${Y.chin+20} ${-sw+10},${Y.sh} ${-sw},${Y.sh+20} C${-sw-4},${Y.sh+60} ${-sw*0.86},${Y.chest} ${-sw*0.8},${Y.waist} C${-sw*0.8},${Y.waist+30} ${-sw*0.84},${Y.hem-10} ${-sw*0.84},${Y.hem} L${sw*0.86},${Y.hem} C${sw*0.86},${Y.hem-20} ${sw*0.82},${Y.waist+20} ${sw*0.8},${Y.waist} C${sw*0.86},${Y.chest} ${sw*0.9},${Y.sh+50} ${sw*0.84},${Y.sh+18} C${sw*0.7},${Y.sh} 30,${Y.chin+18} ${nr} Z`;
 body(g,d,c.suit,[{d:`M${-sw-10},${Y.sh} L${-sw*0.45},${Y.sh+10} C${-sw*0.5},${Y.chest} ${-sw*0.5},${Y.waist} ${-sw*0.55},${Y.hem+10} L${-sw-10},${Y.hem+10} Z`,k:0.8}]);
 // シャツと開いた襟、ゆるめたネクタイ
 const vy=Y.chest+20;
 body(g,`M${nl} L${nr} L${cx+8},${vy} Z`,c.shirt,[{d:`M${nl} L0,${Y.chin+14} L${cx+6},${vy} Z`,k:0.4}]);
 body(g,`M-18,${Y.chin+12} L-8,${Y.chin+34} L2,${Y.chin+18} Z`,c.shirt,[]); body(g,`M16,${Y.chin+14} L22,${Y.chin+36} L8,${Y.chin+20} Z`,c.shirt,[]);
 const kx=4,ky=Y.chin+30;
 body(g,`M${kx-7},${ky} L${kx+8},${ky+1} L${kx+5},${ky+13} L${kx-4},${ky+12} Z`,c.tie,[]);
 body(g,`M${kx-4},${ky+12} L${kx+5},${ky+13} C${kx+12},${ky+50} ${kx+14},${ky+80} ${kx+16},${ky+96} L${kx+6},${ky+108} L${kx-2},${ky+94} C${kx},${ky+70} ${kx-2},${ky+40} ${kx-4},${ky+12} Z`,c.tie,[{d:`M${kx+4},${ky} L${kx+30},${ky} L${kx+30},${ky+110} L${kx+8},${ky+110} Z`,k:0.6}]);
 // 襟(ラペル)
 body(g,`M${nl} C-22,${Y.chin+40} -8,${vy-14} ${cx+8},${vy} L${cx-4},${vy+6} C-24,${vy-16} -38,${Y.chin+46} -40,${Y.chin+34} L-30,${Y.chin+30} L-34,${Y.chin+18} Z`,c.suit,[{d:`M-50,${Y.chin} L-26,${Y.chin} L${cx-6},${vy+10} L-50,${vy+10} Z`,k:0.5}]);
 body(g,`M${nr} C28,${Y.chin+40} 22,${vy-14} ${cx+8},${vy} L${cx+20},${vy-2} C34,${vy-20} 46,${Y.chin+46} 46,${Y.chin+34} L36,${Y.chin+30} L38,${Y.chin+18} Z`,c.suit,[]);
 el('circle',{cx:cx+10,cy:Y.waist-14,r:3,fill:shade(c.suit,0.6),stroke:ST.line,"stroke-width":lw(0.6)},g);
 stroke(g,`M${cx+10},${vy+6} L${cx+12},${Y.hem}`,0.8);
 stroke(g,`M${-sw*0.62},${Y.waist+24} l26,-2 M${sw*0.3},${Y.waist+22} l26,-2`,0.8); // ポケット
}
function torsoOji(g,spec,Y){ const sw=spec.sw, c=spec.col, cx=8;
 const nl=[-22,Y.chin+8], nr=[18,Y.chin+12];
 const d=`M${nl} C-46,${Y.chin+18} ${-sw+12},${Y.sh-4} ${-sw},${Y.sh+18} C${-sw-6},${Y.sh+60} ${-sw*0.92},${Y.chest} ${-sw*0.9},${Y.waist} C${-sw*0.92},${Y.waist+30} ${-sw*0.9},${Y.hem-10} ${-sw*0.88},${Y.hem} L${sw*0.9},${Y.hem} C${sw*0.94},${Y.hem-20} ${sw*0.94},${Y.waist+20} ${sw*0.9},${Y.waist} C${sw*0.92},${Y.chest} ${sw*0.92},${Y.sh+50} ${sw*0.86},${Y.sh+18} C${sw*0.7},${Y.sh-2} 34,${Y.chin+16} ${nr} Z`;
 body(g,d,c.jacket,[{d:`M${-sw-10},${Y.sh} L${-sw*0.55},${Y.sh+14} C${-sw*0.6},${Y.chest} ${-sw*0.6},${Y.waist} ${-sw*0.64},${Y.hem+10} L${-sw-10},${Y.hem+10} Z`,k:0.7}]);
 // 中の服(前の開き)
 const L0=cx-26, R0=cx+30;
 body(g,`M${nl} C-8,${Y.chin+24} 8,${Y.chin+24} ${nr} L${R0},${Y.hem} L${L0},${Y.hem} Z`,c.tee,[{d:`M-60,${Y.chin} L${L0+12},${Y.chin} L${L0+10},${Y.hem} L-60,${Y.hem} Z`,k:0.5},{d:`M-60,${Y.chin} L60,${Y.chin} L60,${Y.chin+30} C10,${Y.chin+40} -20,${Y.chin+40} -60,${Y.chin+28} Z`,k:0.35}]);
 if(spec.henley){ stroke(g,`M${cx},${Y.chin+24} L${cx+1},${Y.chest-6}`,0.7); for(const k of [0,1,2]) el('circle',{cx:cx+2,cy:Y.chin+36+k*15,r:2.2,fill:'#e8e8e8',stroke:ST.line,"stroke-width":lw(0.5)},g); }
 stroke(g,`M${nl[0]+2},${nl[1]+6} C${L0-2},${Y.chest-20} ${L0},${Y.waist} ${L0},${Y.hem}`,1.0);
 stroke(g,`M${nr[0]-2},${nr[1]+6} C${R0+2},${Y.chest-20} ${R0},${Y.waist} ${R0},${Y.hem}`,1.0);
 // えり
 body(g,`M-22,${Y.chin+8} C-38,${Y.chin+4} -50,${Y.chin+16} -54,${Y.chin+30} L-28,${Y.chin+42} C-28,${Y.chin+28} -26,${Y.chin+16} -22,${Y.chin+8} Z`,c.jacket,[{d:`M-70,${Y.chin} L-40,${Y.chin} L-36,${Y.chin+50} L-70,${Y.chin+50} Z`,k:0.6}]);
 body(g,`M18,${Y.chin+12} C34,${Y.chin+6} 46,${Y.chin+16} 52,${Y.chin+30} L28,${Y.chin+44} C28,${Y.chin+30} 24,${Y.chin+18} 18,${Y.chin+12} Z`,c.jacket,[]);
 // 胸ポケット
 body(g,`M${-sw*0.62},${Y.chest-10} L${-sw*0.3},${Y.chest-12} L${-sw*0.3},${Y.chest+26} L${-sw*0.6},${Y.chest+28} Z`,c.jacket,[{d:`M-200,${Y.chest-14} L200,${Y.chest-14} L200,${Y.chest-2} L-200,${Y.chest} Z`,k:0.5}]);
 stroke(g,`M${-sw*0.86},${Y.hem-12} L${L0},${Y.hem-12} M${R0},${Y.hem-12} L${sw*0.88},${Y.hem-12}`,0.7,shade(c.jacket,0.6,ST.tint));
 if(spec.towel){ const t=c.towel;
  body(g,`M-30,${Y.chin+4} C-10,${Y.chin+16} 14,${Y.chin+16} 30,${Y.chin+6} L36,${Y.chin+20} C14,${Y.chin+34} -14,${Y.chin+34} -38,${Y.chin+18} Z`,t,[{d:`M-40,${Y.chin+20} C-10,${Y.chin+36} 20,${Y.chin+30} 40,${Y.chin+20} L40,${Y.chin+40} L-40,${Y.chin+40} Z`,k:0.6}]);
  body(g,`M-36,${Y.chin+16} C-40,${Y.chin+60} -36,${Y.chest+30} -34,${Y.chest+50} L-12,${Y.chest+52} C-14,${Y.chest+20} -18,${Y.chin+60} -14,${Y.chin+26} Z`,t,[{d:`M-40,${Y.chin} L-29,${Y.chin} L-27,${Y.chest+60} L-40,${Y.chest+60} Z`,k:0.55}]);
  body(g,`M22,${Y.chin+22} C24,${Y.chin+60} 26,${Y.chest+20} 28,${Y.chest+40} L46,${Y.chest+38} C44,${Y.chest+10} 42,${Y.chin+60} 38,${Y.chin+18} Z`,t,[]);
  for(const [x0,x1,yy] of [[-35,-13,Y.chest+38],[27,45,Y.chest+26]]){ stroke(g,`M${x0},${yy} L${x1},${yy}`,1.6,'#fff'); stroke(g,`M${x0},${yy-7} L${x1},${yy-7}`,0.9,'#fff'); }
 }
}

function legs(g,spec,Y,pants,shoe,shoeHi){ const sw=spec.sw;
 const near=[[-sw*0.42,Y.crotch-40],[-sw*0.4,Y.knee],[-sw*0.36,-16]], far=[[sw*0.36,Y.crotch-40],[sw*0.5,Y.knee-4],[sw*0.5,-12]];
 const W=spec.kind==='oji'?[56,42,36]:[48,38,32];
 body(g,limbD(far,W).d,shade(pants,0.25,ST.tint),[{d:limbD(far.map(p=>[p[0]-8,p[1]]),W.map(w=>w*0.5)).d,k:0.7}]);
 // 腰まわり
 body(g,`M${-sw*0.78},${Y.waist+10} L${sw*0.8},${Y.waist+10} L${sw*0.62},${Y.crotch} L${-sw*0.66},${Y.crotch} Z`,pants,[{d:`M${-sw},${Y.waist} L${-sw*0.3},${Y.waist} L${-sw*0.4},${Y.crotch+20} L${-sw},${Y.crotch+20} Z`,k:0.7}],{stroke:'none'});
 body(g,limbD(near,W).d,pants,[{d:limbD(near.map(p=>[p[0]-W[0]*0.3,p[1]]),W.map(w=>w*0.45)).d,k:0.8}]);
 stroke(g,`M${near[1][0]+6},${Y.knee-30} q-4,10 2,20 M${near[0][0]+10},${Y.crotch-10} C${near[0][0]+14},${Y.crotch+30} ${near[1][0]+12},${Y.knee-60} ${near[1][0]+10},${Y.knee-40}`,0.6,shade(pants,0.6,ST.tint));
 for(const [p,k] of [[far,0.25],[near,0]]){ const a=p[2]; const sd=`M${a[0]-18},${a[1]-6} C${a[0]-22},${a[1]+10} ${a[0]-14},${a[1]+16} ${a[0]},${a[1]+16} L${a[0]+44},${a[1]+16} C${a[0]+54},${a[1]+16} ${a[0]+54},${a[1]+4} ${a[0]+40},${a[1]} C${a[0]+28},${a[1]-4} ${a[0]+16},${a[1]-10} ${a[0]+14},${a[1]-12} Z`;
  body(g,sd,k?shade(shoe,k,ST.tint):shoe,[{d:`M${a[0]-30},${a[1]+8} L${a[0]+60},${a[1]+8} L${a[0]+60},${a[1]+20} L${a[0]-30},${a[1]+20} Z`,c:shoeHi||shade(shoe,0.6,ST.tint)}]); }
}
function person(G,spec,pose){
 ST=Object.assign({},ST,spec.style||{});
 const dir=pose.dir||1, s=pose.s||1; const sc=(pose.H||(spec.kind==='oji'?960:1000))/(spec.n*100)*s; SC=sc*(pose.view||1);
 const R=el('g',{transform:`translate(${pose.x},${pose.y}) scale(${sc*dir},${sc})`},G);
 const Y=layout(spec), c=spec.col;
 el('ellipse',{cx:10,cy:4,rx:spec.sw*1.3,ry:14,fill:'#000',opacity:0.18},R);
 const aN=armPose(spec,Y,-1,(pose.armN)||'rest'), aF=armPose(spec,Y,1,(pose.armF)||'rest');
 const cloth=spec.kind==='oji'?c.jacket:c.suit, AW=spec.kind==='oji'?[44,36,30]:[36,30,25];
 const skinH=spec.col.skin;
 drawArm(R,aF,AW.map(w=>w*0.94),shade(cloth,0.2,ST.tint),skinH,'rest',true);
 legs(R,spec,Y,c.pants,c.shoe,c.shoeHi);
 if(spec.kind==='oji') torsoOji(R,spec,Y); else torsoWaka(R,spec,Y);
 // 首
 const N=el('g',{transform:spec.kind==='oji'?`translate(0,${Y.chin}) scale(1.25,1) translate(0,${-Y.chin})`:''},R);
 body(N,`M-24,${Y.chin-30} C-24,${Y.chin+4} -26,${Y.chin+12} -22,${Y.chin+16} C-4,${Y.chin+22} 12,${Y.chin+20} 18,${Y.chin+14} C16,${Y.chin+4} 16,${Y.chin-10} 18,${Y.chin-24} Z`,skinH,[{d:`M-30,${Y.chin-30} L30,${Y.chin-30} L30,${Y.chin-6} C14,${Y.chin+2} -6,${Y.chin+4} -30,${Y.chin-2} Z`,k:0.7}]);
 if(spec.kind==='oji'&&spec.towel){} 
 // 頭
 const H=el('g',{transform:`translate(4,${Y.top+50}) rotate(${pose.tilt||0})`},R);
 if(spec.kind==='waka'){ face(H,spec,pose.expr||'normal',pose.look); hairWaka(H,spec); }
 else { face(H,spec,pose.expr||'normal',pose.look); capOji(H,spec); }
 // 手前の腕
 if(pose.bag){ const w=aN[2]; const bg=el('g',{transform:`translate(${w[0]+6},${w[1]+30})`},R);
  stroke(bg,'M-12,-16 C-12,-34 12,-34 12,-16',2.2,ST.line); body(bg,'M-70,-16 L66,-16 L62,84 L-66,84 Z',c.bag,[{d:'M-80,50 L80,50 L80,90 L-80,90 Z',k:0.6}]); stroke(bg,'M-60,8 L56,8',0.6,lighten(c.bag,0.2)); }
 drawArm(R,aN,AW,cloth,skinH,pose.handN||(pose.bag?'rest':'rest'),true);
 return {R,Y,sc};
}
