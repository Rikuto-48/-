// short01 から流用した字幕・カード・メモ(セーフゾーンの位置は同じ)
function sub(ui,line,t){ // bottom subtitle, kept clear of Shorts buttons (right) and title area (bottom)
 const u=clamp((t-line.s)/0.12,0,1); const p=el('g',{opacity:u},ui);
 const rows=line.txt.split('\n'); const fs=50; const h=rows.length*68+44; const y0=1340-h/2;
 el('rect',{x:50,y:y0,width:840,height:h,rx:28,fill:'#ffffff',opacity:0.95,filter:'url(#shadow)'},p);
 const tagc=line.who==='初'?'#c4a06a':'#d42a2f'; const tag=line.who==='初'?'若手':'おっちゃん';
 el('rect',{x:76,y:y0-28,width:150,height:52,rx:26,fill:tagc},p);
 el('text',{x:151,y:y0+8,"text-anchor":"middle","font-size":30,"font-weight":700,fill:'#fff'},p,tag);
 rows.forEach((r,i)=>el('text',{x:470,y:y0+70+i*68,"text-anchor":"middle","font-size":fs,"font-weight":700,fill:'#1d2733'},p,r));
}
function bigText(ui,rows,y,op,fs,fill,stroke){ if(op<=0)return; const p=el('g',{opacity:op},ui);
 rows.forEach((r,i)=>{el('text',{x:540,y:y+i*(fs*1.25),"text-anchor":"middle","font-size":fs,"font-weight":900,fill:'none',stroke:stroke,"stroke-width":fs*0.22,"stroke-linejoin":'round'},p,r);
  el('text',{x:540,y:y+i*(fs*1.25),"text-anchor":"middle","font-size":fs,"font-weight":900,fill:fill},p,r);});}
function smallNote(ui,txt,y,op){ if(op<=0)return; const p=el('g',{opacity:op},ui);
 const w=Math.min(1000,txt.length*27+50); el('rect',{x:540-w/2,y:y-38,width:w,height:56,rx:14,fill:'#000',opacity:0.55},p);
 el('text',{x:540,y:y,"text-anchor":"middle","font-size":30,"font-weight":500,fill:'#fff'},p,txt);}

function card(U,x,y,w,hh,op,dy){ const g=el('g',{opacity:op,transform:`translate(0,${(1-op)*(dy||30)})`},U);
 el('rect',{x:x,y:y,width:w,height:hh,rx:24,fill:'#ffffff',opacity:0.96,filter:'url(#shadow)'},g); return g;}
function iconCheck(g,cx,cy){ el('rect',{x:cx-42,y:cy-52,width:84,height:104,rx:10,fill:'#fff6e0',stroke:'#1d2733',"stroke-width":5},g);
 for(let k=0;k<3;k++){ el('path',{d:`M${cx-28},${cy-28+k*28} l8,8 l14,-16`,stroke:'#d42a2f',"stroke-width":6,fill:'none',"stroke-linecap":'round'},g);
  el('line',{x1:cx,y1:cy-24+k*28,x2:cx+28,y2:cy-24+k*28,stroke:'#1d2733',"stroke-width":5,"stroke-linecap":'round'},g);}}
function iconPeople(g,cx,cy){ for(const [dx,c] of [[-24,'#3a6fb8'],[24,'#2f8f7a']]){ el('circle',{cx:cx+dx,cy:cy-26,r:17,fill:c},g);
  el('path',{d:`M${cx+dx-28},${cy+40} Q${cx+dx-28},${cy-4} ${cx+dx},${cy-4} Q${cx+dx+28},${cy-4} ${cx+dx+28},${cy+40} Z`,fill:c},g);}
 el('circle',{cx:cx+44,cy:cy-44,r:16,fill:'#ffe066',stroke:'#1d2733',"stroke-width":4},g);
 el('path',{d:`M${cx+37},${cy-44} l5,5 l9,-10`,stroke:'#1d2733',"stroke-width":4,fill:'none'},g);}
function iconTalk(g,cx,cy){ el('path',{d:`M${cx-50},${cy-48} h64 a12,12 0 0 1 12,12 v34 a12,12 0 0 1 -12,12 h-40 l-16,16 v-16 h-8 a12,12 0 0 1 -12,-12 v-34 a12,12 0 0 1 12,-12 Z`,fill:'#d42a2f'},g);
 el('text',{x:cx-18,y:cy-14,"text-anchor":"middle","font-size":36,"font-weight":900,fill:'#fff'},g,'?');
 el('path',{d:`M${cx+6},${cy+2} h40 a10,10 0 0 1 10,10 v26 a10,10 0 0 1 -10,10 h-4 v12 l-12,-12 h-24 a10,10 0 0 1 -10,-10 v-26 a10,10 0 0 1 10,-10 Z`,fill:'#3a6fb8'},g);}
function towelIcon(g,cx,cy){ el('rect',{x:cx-50,y:cy-22,width:100,height:44,rx:8,fill:'#d42a2f'},g);
 el('rect',{x:cx-50,y:cy-8,width:100,height:6,fill:'#fff'},g); el('rect',{x:cx-50,y:cy+5,width:100,height:4,fill:'#fff'},g);}

function memoClose(U,t){ const fin=prog(t,TA.memo0,TA.memo0+.25)*(1-prog(t,TA.memo1-.2,TA.memo1)); if(fin<=0) return;
 const g=el('g',{opacity:fin},U); el('rect',{x:0,y:0,width:1080,height:1920,fill:'#0d1420',opacity:0.55},g);
 const cg=el('g',{transform:`translate(0,${(1-fin)*40}) rotate(${-2+fin*1},540,600)`},g);
 el('rect',{x:110,y:270,width:860,height:700,rx:22,fill:'#fffdf4',filter:'url(#shadow)'},cg);
 for(let k=0;k<9;k++) el('circle',{cx:170+k*90,cy:300,r:11,fill:'#c9c2b0'},cg);
 for(let k=0;k<11;k++) el('line',{x1:140,y1:400+k*52,x2:940,y2:400+k*52,stroke:'#dfe8f0',"stroke-width":2},cg);
 el('line',{x1:190,y1:330,x2:190,y2:960,stroke:'#f2b8b8',"stroke-width":3},cg);
 el('text',{x:540,y:390,"text-anchor":"middle","font-size":48,"font-weight":900,fill:'#1d2733'},cg,'今の仕事で一番しんどいこと');
 el('text',{x:220,y:520,"font-size":40,"font-weight":700,fill:'#d42a2f'},cg,'1行で:');
 el('line',{x1:360,y1:530,x2:910,y2:530,stroke:'#9aa7b2',"stroke-width":4,"stroke-dasharray":'14 10'},cg);
 // pencil scribble (no words) drawn while "1行で書いてみんさい"
 const w=prog(t,TA.o4b,TA.o4b+1.6); if(w>0){ let d='M370,515'; const n=Math.floor(28*w); for(let k=1;k<=n;k++){ d+=` L${370+k*19},${515+((k%2)?-16:4)+Math.sin(k)*4}`; }
   el('path',{d:d,stroke:'#2a4fa0',"stroke-width":5,fill:'none',"stroke-linejoin":'round'},cg);
   const px=370+n*19, py=505; const pg=el('g',{transform:`translate(${px},${py}) rotate(35)`},cg);
   el('rect',{x:-9,y:-110,width:18,height:100,rx:4,fill:'#f2b84b'},pg); el('path',{d:'M-9,-10 L0,12 L9,-10 Z',fill:'#e8cfa8'},pg); el('path',{d:'M-3,4 L0,12 L3,4 Z',fill:'#333'},pg);}
 el('text',{x:220,y:680,"font-size":32,"font-weight":500,fill:'#6b7785'},cg,'うまく書かなくてOK。');
 el('text',{x:220,y:732,"font-size":32,"font-weight":500,fill:'#6b7785'},cg,'思いついた言葉で1行だけ。');
}

