// アイコンA案:黄色い背景+集中線+手を挙げるおっちゃん(1024×1024)
function iconA(G,spec){
 el('rect',{width:1024,height:1024,fill:'#ffcf4d'},G);
 const lg=el('g',{opacity:0.55},G); let r=7;
 for(let i=0;i<72;i++){ r=(r*9301+49297)%233280; const a=i/72*Math.PI*2, w=0.012+(r%50)/50*0.018, r0=330+(r%120);
  el('path',{d:`M${560+Math.cos(a)*r0},${470+Math.sin(a)*r0} L${560+Math.cos(a-w)*1100},${470+Math.sin(a-w)*1100} L${560+Math.cos(a+w)*1100},${470+Math.sin(a+w)*1100} Z`,fill:'#fff'},lg); }
 const k=2.6; person(G,spec,{x:585,y:300+spec.n*100*k,dir:1,expr:'grin',armN:'raise',handN:'open',H:spec.n*100*k,view:0.55});
}
