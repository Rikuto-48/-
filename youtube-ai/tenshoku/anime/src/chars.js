// ===== アニメ風キャラクター描画(SVG・コードで描く。外部素材なし) =====
const NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent,txt){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(txt!==undefined)e.textContent=txt;if(parent)parent.appendChild(e);return e;}
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x,0,1);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2};
const easeOut=x=>{x=clamp(x,0,1);return 1-Math.pow(1-x,3)};
const back=x=>{x=clamp(x,0,1);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const lerp=(a,b,u)=>a+(b-a)*u;
const prog=(t,a,b)=>ease((t-a)/(b-a));
let LW=4; // 線の太さ(画面上でほぼ一定になるようカメラ倍率で割る)
const OL='#3a2828';
const D2R=Math.PI/180;

// ---- 色(設定資料と同じ値) ----
const C={
 skinO:'#f2c8a4', skinOs:'#d99c7a', skinW:'#f8dcc4', skinWs:'#e3ad8e',
 cap:'#d63a3a', capS:'#a92a30', capH:'#ef6b5f',
 jacket:'#b8a173', jacketS:'#927c4e', tee:'#f6f3ec', teeS:'#d9d3c6',
 jeans:'#3a4a6a', jeansS:'#27334d', shoe:'#f4f4f2', shoeS:'#c9ccd1',
 towel:'#d63a3a', towelS:'#a92a30', grayH:'#9a9a9c', grayHs:'#6e6e72', brow:'#4a3a34',
 suit:'#2f3b63', suitS:'#222b4a', shirt:'#f7f8fb', shirtS:'#d5dae4', tie:'#2b8f8a', tieS:'#1f6d69',
 hairW:'#22242e', hairWh:'#44506e', pantsW:'#29334f', pantsWs:'#1c2439', shoeW:'#2a2326', bag:'#1f1f24',
 irisO:'#6b4329', irisW:'#2f4a6d', mouth:'#7a2a33', tongue:'#e27a7a', blush:'#f19a86'
};

function line(g,pts,w,col,extra){ return el('path',Object.assign({d:'M'+pts.map(p=>p.join(',')).join(' L'),stroke:col,"stroke-width":w,fill:'none',"stroke-linecap":'round',"stroke-linejoin":'round'},extra||{}),g);}
function shape(g,d,fill,extra){ return el('path',Object.assign({d:d,fill:fill,stroke:OL,"stroke-width":LW,"stroke-linejoin":'round'},extra||{}),g);}
function flat(g,d,fill,extra){ return el('path',Object.assign({d:d,fill:fill},extra||{}),g);}

// ---- 腕(2関節)。side=+1 前側(向いている方)、-1 後ろ側。角度0=真下、プラスで外側→上 ----
function armPts(sx,sy,side,a,e,L1,L2){
 const ex=sx+side*Math.sin(a*D2R)*L1, ey=sy+Math.cos(a*D2R)*L1;
 const b=a+e; const hx=ex+side*Math.sin(b*D2R)*L2, hy=ey+Math.cos(b*D2R)*L2;
 return {sx,sy,ex,ey,hx,hy,ang:Math.atan2(hy-ey,hx-ex)/D2R};
}
function drawArm(g,P,w,col,colS){
 line(g,[[P.sx,P.sy],[P.ex,P.ey],[P.hx,P.hy]],w+2*LW,OL);
 line(g,[[P.sx,P.sy],[P.ex,P.ey],[P.hx,P.hy]],w,col);
 // 袖の影(内側)
 line(g,[[lerp(P.sx,P.ex,.15),lerp(P.sy,P.ey,.15)+w*.25],[P.ex,P.ey+w*.22],[lerp(P.ex,P.hx,.8),lerp(P.ey,P.hy,.8)+w*.2]],w*.32,colS,{opacity:.85});
 // 袖口
 const cx=lerp(P.ex,P.hx,.86), cy=lerp(P.ey,P.hy,.86);
 el('circle',{cx:cx,cy:cy,r:w*.5,fill:col,stroke:OL,"stroke-width":LW},g);
}
function hand(g,x,y,ang,shp,skin,skinS,flip){
 const h=el('g',{transform:`translate(${x},${y}) rotate(${ang-90}) scale(${(flip?-1:1)*1.25},1.25)`},g);
 const st={stroke:OL,"stroke-width":LW,"stroke-linejoin":'round'};
 if(shp==='open'||shp==='wave'){
  el('path',Object.assign({d:'M-20,0 Q-26,26 -18,40 L-18,58 Q-14,64 -10,58 L-9,44 L-6,64 Q-1,70 3,64 L3,46 L8,62 Q13,67 16,60 L14,44 L20,54 Q25,57 26,50 L20,30 Q22,8 16,0 Z',fill:skin},st),h);
  el('path',Object.assign({d:'M-18,8 Q-34,14 -38,30 Q-38,36 -32,34 Q-24,24 -16,22 Z',fill:skin},st),h);
  flat(h,'M-14,30 Q0,36 14,30 L12,40 Q0,44 -12,40 Z',skinS,{opacity:.45});
 } else if(shp==='thumb'){ // 握りこぶし+親指(前腕の向きに立てる)
  el('path',Object.assign({d:'M-24,30 Q-30,58 -20,72 Q-12,80 -6,70 L-8,36 Z',fill:skin},st),h);
  el('rect',Object.assign({x:-20,y:0,width:44,height:46,rx:16,fill:skin},st),h);
  for(let k=0;k<3;k++) line(h,[[-4+k*11,16],[18,16+k*0]],0,OL);
  for(let k=0;k<3;k++) line(h,[[12,8+k*12],[24,8+k*12]],LW*.7,OL);
 } else if(shp==='point'){
  el('rect',Object.assign({x:-20,y:2,width:40,height:40,rx:14,fill:skin},st),h);
  el('rect',Object.assign({x:-8,y:30,width:16,height:46,rx:8,fill:skin},st),h);
  el('path',Object.assign({d:'M-18,14 Q-32,22 -28,32 Q-20,34 -14,28 Z',fill:skin},st),h);
 } else if(shp==='hold'){ // メモを持つ
  el('rect',Object.assign({x:-20,y:2,width:40,height:42,rx:15,fill:skin},st),h);
  el('path',Object.assign({d:'M-18,12 Q-34,16 -32,30 Q-24,32 -14,24 Z',fill:skin},st),h);
 } else { // fist / relax
  el('rect',Object.assign({x:-21,y:2,width:42,height:44,rx:17,fill:skin},st),h);
  line(h,[[-10,36],[10,36]],LW*.7,OL,{opacity:.6});
 }
 return h;
}

// ---- 目(アニメ風:白目・虹彩グラデ・瞳孔・ハイライト2つ・太い上まつげ) ----
function eye(g,x,y,rx,ry,iris,irisId,st,mir,far){
 const sx=far?0.86:1; const e=el('g',{transform:`translate(${x},${y}) scale(${sx*(mir?-1:1)},1)`},g);
 const mode=st.mode; // open, joy, closed, wide, half
 if(mode==='joy'){ // にっこり目(へ の字の逆)
  line(e,[[-rx,4],[-rx*.5,-ry*.6],[rx*.5,-ry*.6],[rx,4]],LW*1.6,OL); return; }
 if(mode==='closed'){ line(e,[[-rx,0],[0,ry*.35],[rx,0]],LW*1.6,OL); return; }
 const op=mode==='half'?0.55:(mode==='wide'?1.12:1); const ryy=ry*op;
 const id='ec'+Math.random().toString(36).slice(2,8);
 const cp=el('clipPath',{id:id},e); el('ellipse',{cx:0,cy:0,rx:rx,ry:ryy},cp);
 el('ellipse',{cx:0,cy:0,rx:rx,ry:ryy,fill:'#ffffff'},e);
 const ig=el('g',{"clip-path":`url(#${id})`},e);
 const lx=(st.look||0)*rx*.3, ly=(st.lookY||0)*ry*.2;
 const ir=mode==='wide'?rx*.55:rx*.74;
 el('ellipse',{cx:lx,cy:ly-ryy*.02,rx:ir,ry:ir*1.18,fill:`url(#${irisId})`},ig);
 el('ellipse',{cx:lx,cy:ly+ryy*.04,rx:ir*.45,ry:ir*.55,fill:'#1b1414'},ig);
 el('ellipse',{cx:0,cy:-ryy*.95,rx:rx*1.1,ry:ryy*.45,fill:'#000',opacity:.18},ig); // まぶたの影
 el('circle',{cx:lx-ir*.35,cy:ly-ir*.38,r:ir*.32,fill:'#fff'},ig);
 el('circle',{cx:lx+ir*.38,cy:ly+ir*.42,r:ir*.15,fill:'#fff',opacity:.9},ig);
 el('ellipse',{cx:0,cy:0,rx:rx,ry:ryy,fill:'none',stroke:OL,"stroke-width":LW*.6,opacity:.5},e);
 // 上まつげ:目の上をなぞる太い帯。目じり側を太く、小さくはねる
 const T=ryy*.26+2;
 el('path',{d:`M${-rx*1.08},${-ryy*.05} Q${-rx*.85},${-ryy*1.08} 0,${-ryy*1.06} Q${rx*.9},${-ryy*1.02} ${rx*1.12},${-ryy*.1} L${rx*1.3},${-ryy*.32} Q${rx*1.08},${-ryy*1.02-T} 0,${-ryy*1.06-T} Q${-rx*.95},${-ryy*1.08-T*.6} ${-rx*1.08},${-ryy*.05} Z`,fill:OL},e);
 line(e,[[-rx*.6,ryy*1.02],[rx*.6,ryy*1.02]],LW*.6,OL,{opacity:.55});
}
function brow(g,x,y,len,th,ang,col,mir){
 const b=el('g',{transform:`translate(${x},${y}) rotate(${ang}) scale(${mir?-1:1},1)`},g);
 el('path',{d:`M${-len/2},${th*.3} Q0,${-th*1.1} ${len/2},${-th*.1} L${len/2-2},${th*.6} Q0,${-th*.2} ${-len/2},${th*1.1} Z`,fill:col,stroke:col,"stroke-width":LW*.5,"stroke-linejoin":'round'},b);
}
// 口:'_' 閉じ, m, c, a, i, u, e, o / smile=口角
const MOUTH={_:[16,1.5],m:[13,0.8],c:[11,6],a:[19,18],i:[21,8],u:[9,9],e:[18,12],o:[13,16]};
function mouth(g,x,y,vis,mix,smile,big){
 const k=big||1; const A=MOUTH[vis[0]]||MOUTH._, B=MOUTH[vis[1]]||MOUTH._;
 const rx=lerp(A[0],B[0],mix)*k, ry=lerp(A[1],B[1],mix)*k;
 if(ry<3){ // 閉じた口:笑みの線
  el('path',{d:`M${x-rx},${y-smile*4} Q${x},${y+3+smile*7} ${x+rx},${y-smile*4}`,stroke:OL,"stroke-width":LW*1.1,fill:'none',"stroke-linecap":'round'},g); return; }
 const up=smile*3;
 const d=`M${x-rx},${y-up} Q${x},${y-ry*.55-up*.2} ${x+rx},${y-up} Q${x+rx*.7},${y+ry*1.1} ${x},${y+ry*1.15} Q${x-rx*.7},${y+ry*1.1} ${x-rx},${y-up} Z`;
 el('path',{d:d,fill:C.mouth,stroke:OL,"stroke-width":LW,"stroke-linejoin":'round'},g);
 if(ry>7) el('ellipse',{cx:x,cy:y+ry*.72,rx:rx*.55,ry:ry*.35,fill:C.tongue},g);
 if(rx>15&&ry>5) el('path',{d:`M${x-rx*.75},${y-up*.7-ry*.1} Q${x},${y-ry*.45} ${x+rx*.75},${y-up*.7-ry*.1} L${x+rx*.6},${y+ry*.12} Q${x},${y-ry*.05} ${x-rx*.6},${y+ry*.12} Z`,fill:'#fff'},g);
}

// ========== 広島のおっちゃん ==========
// st: x,y,s,dir(+1=右向き), mode(目), expr, vis[2], vmix, armF{a,e,h}, armB{a,e,h}, head(傾き), lean, bob, breath, towel('neck'|'up'), blink
function oji(g,st){
 const dir=st.dir||1, s=st.s||1;
 const R=el('g',{transform:`translate(${st.x},${st.y+(st.bob||0)}) scale(${s*dir},${s})`},g);
 const br=st.breath||0; // 呼吸
 // 影
 el('ellipse',{cx:0,cy:4,rx:150,ry:22,fill:'#000',opacity:.22},R);
 // 脚・靴
 const lg=el('g',{},R);
 shape(lg,'M-92,-430 L-84,-40 L-18,-40 L-8,-360 L8,-360 L18,-40 L84,-40 L92,-430 Z',C.jeans);
 flat(lg,'M-14,-360 L-8,-360 L18,-40 L40,-40 L44,-300 Z',C.jeansS,{opacity:.8});
 flat(lg,'M60,-420 L84,-40 L70,-40 L52,-380 Z',C.jeansS,{opacity:.6});
 line(lg,[[-60,-300],[-56,-120]],LW*.6,C.jeansS);
 for(const sx of [-1,1]){ shape(lg,`M${sx*12},-46 Q${sx*14},-4 ${sx*40},-2 L${sx*112},-2 Q${sx*122},-18 ${sx*100},-34 L${sx*86},-48 Z`,C.shoe);
  flat(lg,`M${sx*14},-12 L${sx*114},-12 L${sx*112},-2 L${sx*40},-2 Z`,C.shoeS); }
 const lean=st.lean||0;
 const U=el('g',{transform:`rotate(${lean},0,-430) translate(0,${-br*4})`},R);
 const SH={x:108,y:-668};
 const Pf=armPts(SH.x,SH.y,1,(st.armF||{}).a||8,(st.armF||{}).e||-6,150,140);
 const Pb=armPts(-SH.x,SH.y,-1,(st.armB||{}).a||8,(st.armB||{}).e||-6,150,140);
 // 後ろの腕
 drawArm(U,Pb,50,C.jacket,C.jacketS);
 hand(U,Pb.hx,Pb.hy,Pb.ang,(st.armB||{}).h||'fist',C.skinO,C.skinOs,true);
 // 胴(ジャケット+Tシャツ)
 shape(U,'M-104,-410 L-118,-640 Q-118,-700 -62,-712 L62,-712 Q118,-700 118,-640 L104,-410 Q0,-396 -104,-410 Z',C.jacket);
 flat(U,'M-40,-712 L40,-712 L28,-405 L-28,-405 Z',C.tee);
 flat(U,'M-28,-470 L28,-470 L28,-405 L-28,-405 Z',C.teeS,{opacity:.7});
 shape(U,'M-40,-712 L-18,-640 L-30,-560 L-28,-404',null,{fill:'none'}); shape(U,'M40,-712 L18,-640 L30,-560 L28,-404',null,{fill:'none'});
 flat(U,'M-104,-410 L-110,-560 Q-80,-520 -40,-520 L-30,-404 Z',C.jacketS,{opacity:.55});
 flat(U,'M104,-410 L110,-560 Q80,-520 40,-520 L30,-404 Z',C.jacketS,{opacity:.55});
 line(U,[[-92,-500],[-52,-500]],LW*.8,OL); line(U,[[92,-500],[52,-500]],LW*.8,OL); // ポケット
 // タオルを頭上に広げる
 if(st.towel==='up'){
  const a=[Pb.hx,Pb.hy], b=[Pf.hx,Pf.hy]; const sag=26;
  shape(U,`M${a[0]},${a[1]-26} Q${(a[0]+b[0])/2},${(a[1]+b[1])/2-26+sag} ${b[0]},${b[1]-26} L${b[0]},${b[1]+30} Q${(a[0]+b[0])/2},${(a[1]+b[1])/2+30+sag} ${a[0]},${a[1]+30} Z`,C.towel);
  for(const off of [-12,14]) line(U,[[a[0]+30,a[1]+off+4],[(a[0]+b[0])/2,(a[1]+b[1])/2+off+sag],[b[0]-30,b[1]+off+4]],off<0?4:7,'#ffffff');
  }
 // 首・頭
 const H=el('g',{transform:`rotate(${st.head||0},0,-712)`},U);
 shape(H,'M-30,-748 L-28,-700 Q0,-690 28,-700 L30,-748 Z',C.skinO);
 flat(H,'M-30,-748 L30,-748 L29,-722 Q0,-712 -29,-722 Z',C.skinOs);
 // タオル(首)
 if(st.towel!=='up'&&st.towel!=='none'){
  shape(U,'M-62,-716 Q0,-690 62,-716 L74,-690 Q0,-660 -74,-690 Z',C.towel);
  for(const sx of [-1,1]){ shape(U,`M${sx*44},-700 L${sx*70},-700 L${sx*66},-540 L${sx*36},-540 Z`,C.towel);
   line(U,[[sx*38,-562],[sx*66,-562]],7,'#ffffff'); line(U,[[sx*38,-578],[sx*67,-578]],4,'#ffffff');
   flat(U,`M${sx*36},-540 L${sx*66},-540 L${sx*67},-556 L${sx*37},-556 Z`,C.towelS,{opacity:.6});
   for(let k=0;k<4;k++) line(U,[[sx*(40+k*8),-540],[sx*(40+k*8),-530]],LW*.8,C.towel); }
 }
 const fx=st.fx===undefined?10:st.fx; // 顔パーツの向き(3/4)
 // 耳
 for(const sx of [-1,1]){ shape(H,`M${sx*86},-850 Q${sx*112},-856 ${sx*108},-820 Q${sx*104},-796 ${sx*84},-800 Z`,C.skinO); }
 // 顔
 shape(H,'M-90,-880 Q-94,-790 -60,-752 Q-24,-726 0,-726 Q24,-726 60,-752 Q94,-790 90,-880 Q88,-950 0,-954 Q-88,-950 -90,-880 Z',C.skinO);
 flat(H,'M-90,-880 Q-94,-790 -60,-752 Q-24,-726 0,-726 Q-44,-740 -66,-790 Q-82,-830 -80,-880 Z',C.skinOs,{opacity:.35});
 // もみあげ・後ろ髪(白髪まじりの短髪)
 for(const sx of [-1,1]){ shape(H,`M${sx*96},-900 L${sx*100},-846 L${sx*92},-856 L${sx*90},-826 L${sx*82},-846 L${sx*80},-900 Z`,C.grayH);
  flat(H,`M${sx*92},-896 L${sx*94},-860 L${sx*88},-866 Z`,C.grayHs,{opacity:.7}); }
 // 頬の赤み・ほうれい線(年齢感)
 const ex=st.expr||'normal';
 el('ellipse',{cx:fx-48,cy:-790,rx:20,ry:10,fill:C.blush,opacity:ex==='grin'||ex==='joy'?.5:.3},H);
 el('ellipse',{cx:fx+48,cy:-790,rx:18,ry:10,fill:C.blush,opacity:ex==='grin'||ex==='joy'?.5:.3},H);
 if(ex==='grin'||ex==='joy'||ex==='wink'){ line(H,[[fx-30,-776],[fx-34,-764]],LW*.6,C.skinOs); line(H,[[fx+32,-776],[fx+36,-764]],LW*.6,C.skinOs);}
 // 目
 const eyeY=-818; let mL=st.mode||'open', mR=st.mode||'open';
 if(st.blink) { mL='closed'; mR='closed'; }
 if(ex==='wink'){ mR='joy'; }
 if(ex==='joy'){ mL='joy'; mR='joy'; }
 if(ex==='surprise'){ if(!st.blink){mL='wide';mR='wide';} }
 eye(H,fx-37,eyeY,20,19,C.irisO,'irO',{mode:mL,look:st.look||0},false,false);
 eye(H,fx+37,eyeY,20,19,C.irisO,'irO',{mode:mR,look:st.look||0},true,true);
 // 目じりのしわ
 if(mL!=='wide'){ line(H,[[fx-62,-822],[fx-68,-826]],LW*.6,C.skinOs); line(H,[[fx-62,-814],[fx-68,-812]],LW*.6,C.skinOs);}
 // 眉
 const bu=ex==='surprise'?-12:(ex==='serious'?4:0); const ba=ex==='serious'?10:(ex==='surprise'?-6:0);
 brow(H,fx-38,-848+bu,40,9,-ba,C.brow,false); brow(H,fx+38,-848+bu,38,9,ba,C.brow,true);
 // 鼻
 el('path',{d:`M${fx+6},-804 Q${fx+12},-786 ${fx+2},-782`,stroke:C.skinOs,"stroke-width":LW*1.1,fill:'none',"stroke-linecap":'round'},H);
 // 口
 const smile=ex==='grin'||ex==='joy'||ex==='wink'?1:(ex==='serious'?-0.3:0.55);
 mouth(H,fx+2,-756,st.vis||['_','_'],st.vmix||0,smile,ex==='surprise'&&(!st.vis||st.vis[1]==='_')?1.1:1);
 if(ex==='surprise'&&(!st.vis||st.vis[1]==='_')) el('ellipse',{cx:fx+2,cy:-754,rx:11,ry:13,fill:C.mouth,stroke:OL,"stroke-width":LW},H);
 // 帽子(無地の赤。マーク・文字なし)。つばは向いている側(+x)に少し張り出す
 const cap=el('g',{},H);
 shape(cap,'M-102,-878 Q-110,-990 -6,-998 Q100,-994 104,-880 Z',C.cap);
 flat(cap,'M34,-990 Q100,-976 104,-880 L66,-880 Q72,-950 34,-990 Z',C.capS,{opacity:.55});
 flat(cap,'M-70,-962 Q-50,-988 -14,-992 Q-56,-978 -76,-936 Z',C.capH,{opacity:.85});
 line(cap,[[-4,-996],[-2,-940],[4,-886]],LW*.7,C.capS); line(cap,[[-4,-996],[52,-956],[70,-884]],LW*.7,C.capS); line(cap,[[-4,-996],[-56,-958],[-70,-884]],LW*.7,C.capS);
 el('circle',{cx:-4,cy:-998,r:9,fill:C.cap,stroke:OL,"stroke-width":LW},cap);
 const bx=fx*.6;
 // つば(上面)
 shape(cap,`M${-100},-886 Q${bx},-904 ${106},-888 Q${128+bx},-884 ${134+bx},-868 Q${100+bx},-858 ${30+bx},-860 Q${-50+bx},-862 ${-96},-872 Z`,C.cap);
 // つばの裏(影)
 flat(cap,`M${-96},-872 Q${-50+bx},-862 ${30+bx},-860 Q${100+bx},-858 ${134+bx},-868 Q${100+bx},-852 ${30+bx},-853 Q${-40+bx},-855 ${-92},-866 Z`,C.capS);
 flat(cap,`M${-40},-896 Q${30+bx},-902 ${100},-888 Q${40+bx},-894 ${-40},-890 Z`,C.capH,{opacity:.6});
 flat(H,`M-84,-850 Q${bx},-832 84,-852 L82,-840 Q${bx},-824 -82,-840 Z`,'#000',{opacity:.12}); // つばの影
 // 前の腕
 drawArm(U,Pf,50,C.jacket,C.jacketS);
 hand(U,Pf.hx,Pf.hy,Pf.ang,(st.armF||{}).h||'fist',C.skinO,C.skinOs,false);
 // 手の世界座標(メモ受け渡し用)
 const toW=(px,py)=>{ const rx=Math.cos(lean*D2R)*(px)-Math.sin(lean*D2R)*(py+430), ry=Math.sin(lean*D2R)*px+Math.cos(lean*D2R)*(py+430)-430; return [st.x+dir*s*rx, st.y+(st.bob||0)+s*(ry-br*4)]; };
 return {handF:toW(Pf.hx,Pf.hy), handB:toW(Pb.hx,Pb.hy), head:toW(0,-850)};
}

// ========== 若手 ==========
function waka(g,st){
 const dir=st.dir||1, s=st.s||1;
 const R=el('g',{transform:`translate(${st.x},${st.y+(st.bob||0)}) scale(${s*dir},${s})`},g);
 const br=st.breath||0;
 el('ellipse',{cx:0,cy:4,rx:130,ry:20,fill:'#000',opacity:.22},R);
 const lg=el('g',{},R);
 shape(lg,'M-78,-440 L-72,-40 L-16,-40 L-6,-370 L6,-370 L16,-40 L72,-40 L78,-440 Z',C.pantsW);
 flat(lg,'M-12,-370 L-6,-370 L16,-40 L36,-40 L40,-310 Z',C.pantsWs,{opacity:.8});
 line(lg,[[-44,-360],[-44,-60]],LW*.5,C.pantsWs); line(lg,[[44,-360],[44,-60]],LW*.5,C.pantsWs);
 for(const sx of [-1,1]){ shape(lg,`M${sx*14},-44 Q${sx*14},-4 ${sx*36},-2 L${sx*100},-2 Q${sx*106},-20 ${sx*84},-34 L${sx*72},-46 Z`,C.shoeW);
  flat(lg,`M${sx*30},-30 Q${sx*60},-36 ${sx*80},-30`,'none',{stroke:'#5a5258',"stroke-width":LW,fill:'none'}); }
 const lean=st.lean||0;
 const U=el('g',{transform:`rotate(${lean},0,-440) translate(0,${-br*4})`},R);
 const SH={x:96,y:-676};
 const Pf=armPts(SH.x,SH.y,1,(st.armF||{}).a||6,(st.armF||{}).e||-4,148,136);
 const Pb=armPts(-SH.x,SH.y,-1,(st.armB||{}).a||6,(st.armB||{}).e||-4,148,136);
 drawArm(U,Pb,44,C.suit,C.suitS);
 hand(U,Pb.hx,Pb.hy,Pb.ang,(st.armB||{}).h||'hold',C.skinW,C.skinWs,true);
 // カバン(後ろの手)
 if(st.bag!==false){ const bg=el('g',{transform:`translate(${Pb.hx},${Pb.hy+30})`},U);
  shape(bg,'M-14,-26 Q0,-48 14,-26',null,{fill:'none',"stroke-width":LW*2.2});
  shape(bg,'M-80,-20 L80,-20 L76,96 L-76,96 Z',C.bag); flat(bg,'M-76,60 L76,60 L76,96 L-76,96 Z','#000',{opacity:.3});
  line(bg,[[-70,6],[70,6]],LW*.6,'#3a3a44'); }
 // 胴(スーツ)
 shape(U,'M-94,-420 L-104,-646 Q-104,-704 -54,-716 L54,-716 Q104,-704 104,-646 L94,-420 Q0,-404 -94,-420 Z',C.suit);
 flat(U,'M-34,-716 L34,-716 L0,-560 Z',C.shirt);
 flat(U,'M-34,-716 L-12,-700 L0,-560 Z',C.shirtS,{opacity:.6});
 // ネクタイ(少しゆるめ・曲がり)
 shape(U,'M-12,-708 L12,-708 L8,-690 L-8,-690 Z',C.tie);
 shape(U,'M-8,-690 L8,-690 L18,-590 L4,-570 L-8,-592 Z',C.tie); flat(U,'M4,-690 L8,-690 L18,-590 L10,-582 Z',C.tieS,{opacity:.8});
 shape(U,'M-34,-716 L-6,-640 L-26,-600 L0,-540',null,{fill:'none'}); shape(U,'M34,-716 L6,-640 L26,-600 L0,-540',null,{fill:'none'});
 flat(U,'M-94,-420 L-100,-560 Q-70,-520 -30,-520 L0,-540 L0,-410 Z',C.suitS,{opacity:.55});
 flat(U,'M94,-420 L100,-560 Q70,-520 30,-520 L0,-540 L0,-410 Z',C.suitS,{opacity:.45});
 el('circle',{cx:0,cy:-500,r:6,fill:'#141a30',stroke:OL,"stroke-width":LW*.6},U); el('circle',{cx:0,cy:-450,r:6,fill:'#141a30',stroke:OL,"stroke-width":LW*.6},U);
 line(U,[[-80,-486],[-40,-486]],LW*.8,OL); line(U,[[80,-486],[40,-486]],LW*.8,OL);
 const H=el('g',{transform:`rotate(${st.head||0},0,-716)`},U);
 shape(H,'M-26,-752 L-24,-704 Q0,-696 24,-704 L26,-752 Z',C.skinW);
 flat(H,'M-26,-752 L26,-752 L25,-726 Q0,-716 -25,-726 Z',C.skinWs);
 const fx=st.fx===undefined?10:st.fx;
 for(const sx of [-1,1]) shape(H,`M${sx*78},-850 Q${sx*102},-856 ${sx*98},-822 Q${sx*94},-800 ${sx*76},-804 Z`,C.skinW);
 shape(H,'M-84,-884 Q-86,-812 -56,-774 Q-22,-740 0,-736 Q22,-740 56,-774 Q86,-812 84,-884 Q82,-952 0,-958 Q-82,-952 -84,-884 Z',C.skinW);
 flat(H,'M-82,-880 Q-84,-800 -44,-756 Q-16,-734 0,-734 Q-36,-748 -58,-800 Q-72,-840 -72,-880 Z',C.skinWs,{opacity:.35});
 const ex=st.expr||'normal';
 el('ellipse',{cx:fx-42,cy:-792,rx:16,ry:8,fill:C.blush,opacity:ex==='joy'||ex==='smile'?.55:.25},H);
 el('ellipse',{cx:fx+42,cy:-792,rx:15,ry:8,fill:C.blush,opacity:ex==='joy'||ex==='smile'?.55:.25},H);
 let mL=st.mode||'open', mR=mL;
 if(ex==='tired'){mL='half';mR='half';}
 if(ex==='joy'){mL='joy';mR='joy';}
 if(ex==='surprise'){mL='wide';mR='wide';}
 if(st.blink){mL='closed';mR='closed';}
 eye(H,fx-35,-824,23,28,C.irisW,'irW',{mode:mL,look:st.look||0},false,false);
 eye(H,fx+35,-824,23,28,C.irisW,'irW',{mode:mR,look:st.look||0},true,true);
 if(ex==='tired'||ex==='worry'){ line(H,[[fx-46,-796],[fx-24,-796]],LW*.6,C.skinWs); line(H,[[fx+24,-796],[fx+46,-796]],LW*.6,C.skinWs); }
 const bu=ex==='surprise'?-12:0; const ba=(ex==='worry'||ex==='tired')?14:(ex==='surprise'?-6:(ex==='joy'||ex==='smile'?-4:0));
 brow(H,fx-36,-870+bu,34,6,-ba,'#2a2a34',false); brow(H,fx+36,-870+bu,32,6,ba,'#2a2a34',true);
 el('path',{d:`M${fx+5},-806 Q${fx+10},-790 ${fx+2},-786`,stroke:C.skinWs,"stroke-width":LW,fill:'none',"stroke-linecap":'round'},H);
 const smile=ex==='joy'||ex==='smile'?1:(ex==='worry'||ex==='tired'?-0.5:0.2);
 mouth(H,fx+2,-764,st.vis||['_','_'],st.vmix||0,smile,0.85);
 // 髪(黒・少しはねた)
 const hr=el('g',{},H);
 // 髪全体を1つの形で(前髪は束ごとに長さを変えたとがり)
 const hp='M-98,-860 Q-110,-950 -54,-988 Q4,-1012 62,-990 Q112,-958 98,-860 L96,-800 L84,-828 L82,-860 L76,-842 L70,-886 L60,-846 L50,-892 L34,-850 L22,-906 L6,-852 L-12,-900 L-24,-846 L-40,-892 L-52,-852 L-64,-884 L-76,-836 L-84,-866 L-86,-822 L-98,-806 Z';
 shape(hr,hp,C.hairW);
 flat(hr,'M-50,-972 Q0,-996 50,-976 Q30,-968 0,-970 Q-30,-970 -50,-972 Z',C.hairWh);
 flat(hr,'M-76,-944 Q-56,-972 -24,-978 Q-50,-960 -66,-930 Z',C.hairWh,{opacity:.8});
 flat(hr,'M18,-972 Q46,-976 68,-958 Q44,-964 20,-962 Z',C.hairWh,{opacity:.7});
 // 束の分かれ目
 for(const p of [[[-40,-930],[-38,-896]],[[34,-930],[32,-880]]]) line(hr,p,LW*.7,OL,{opacity:.55});
 // 寝ぐせ(小さな2本)
 shape(hr,'M6,-1004 Q18,-1030 40,-1028 Q24,-1018 22,-1004 Z',C.hairW,{"stroke-width":LW*.8});
 drawArm(U,Pf,44,C.suit,C.suitS);
 hand(U,Pf.hx,Pf.hy,Pf.ang,(st.armF||{}).h||'fist',C.skinW,C.skinWs,false);
 const toW=(px,py)=>{ const rx=Math.cos(lean*D2R)*px-Math.sin(lean*D2R)*(py+440), ry=Math.sin(lean*D2R)*px+Math.cos(lean*D2R)*(py+440)-440; return [st.x+dir*s*rx, st.y+(st.bob||0)+s*(ry-br*4)]; };
 return {handF:toW(Pf.hx,Pf.hy), head:toW(0,-850)};
}

// ---- アニメ演出 ----
function speedLines(U,cx,cy,t,op,col){ if(op<=0)return; const g=el('g',{opacity:op},U); let r=1234;
 for(let i=0;i<90;i++){ r=(r*9301+49297)%233280; const a=i/90*Math.PI*2+(r/233280)*0.05; const w=0.006+((r%97)/97)*0.012;
  const r0=300+((r*7)%260)+Math.sin(t*30+i)*30, r1=1500;
  el('path',{d:`M${cx+Math.cos(a)*r0},${cy+Math.sin(a)*r0} L${cx+Math.cos(a-w)*r1},${cy+Math.sin(a-w)*r1} L${cx+Math.cos(a+w)*r1},${cy+Math.sin(a+w)*r1} Z`,fill:col||'#fff'},g);} }
function sparkle(g,x,y,r,op){ if(op<=0)return; el('path',{d:`M${x},${y-r} Q${x+r*.15},${y-r*.15} ${x+r},${y} Q${x+r*.15},${y+r*.15} ${x},${y+r} Q${x-r*.15},${y+r*.15} ${x-r},${y} Q${x-r*.15},${y-r*.15} ${x},${y-r} Z`,fill:'#fff6c8',opacity:op},g); }
function bang(g,x,y,sc,op){ if(op<=0)return; const b=el('g',{transform:`translate(${x},${y}) scale(${sc})`,opacity:op},g);
 el('path',{d:'M-14,-70 L14,-70 L8,10 L-8,10 Z',fill:'#ffe14d',stroke:OL,"stroke-width":5,"stroke-linejoin":'round'},b); el('circle',{cx:0,cy:34,r:12,fill:'#ffe14d',stroke:OL,"stroke-width":5},b);
 for(const a of [-50,-20,20,50]) line(b,[[Math.sin(a*D2R)*90,-Math.cos(a*D2R)*90-10],[Math.sin(a*D2R)*120,-Math.cos(a*D2R)*120-10]],6,'#ffe14d'); }
function sweat(g,x,y,sc,op){ if(op<=0)return; const s=el('g',{transform:`translate(${x},${y}) scale(${sc})`,opacity:op},g);
 el('path',{d:'M0,-26 Q16,0 12,12 Q0,26 -12,12 Q-16,0 0,-26 Z',fill:'#bfe6ff',stroke:'#3d6e9a',"stroke-width":3},s); el('ellipse',{cx:-4,cy:6,rx:3,ry:6,fill:'#fff'},s); }
function heartBeatMarks(g,x,y,op){ if(op<=0)return; for(let k=0;k<3;k++) line(g,[[x+k*14,y-k*8],[x+k*14+10,y-k*8-22]],5,OL,{opacity:op}); }

// 共通 defs(虹彩グラデ)
function defsInto(svg){ const d=el('defs',{},svg);
 for(const [id,c1,c2] of [['irO','#3a2416','#a2703f'],['irW','#162238','#5f86b5']]){ const r=el('linearGradient',{id:id,x1:0,y1:0,x2:0,y2:1},d); el('stop',{offset:0,"stop-color":c1},r); el('stop',{offset:1,"stop-color":c2},r); }
 return d; }
