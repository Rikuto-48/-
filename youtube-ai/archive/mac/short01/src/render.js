const {chromium}=require('playwright');const fs=require('fs');
const LINES=[
 {s:0.2,d:3.09,who:'初',txt:'初めてのMac、\nPro買っとけば間違いないん?'},
 {s:3.45,d:1.44,who:'店',txt:'普段、何に使うん?'},
 {s:5.05,d:3.72,who:'初',txt:'ネットとChatGPT。\nあと、たまに動画編集'},
 {s:9.0,d:2.35,who:'店',txt:'その使い方なら、\nまずAirを見てみ'},
 {s:11.9,d:2.40,who:'店',txt:'予算を抑えたいなら\nNeoも候補じゃね'},
 {s:16.0,d:3.54,who:'店',txt:'重い動画編集を長時間やるなら、\nProも比べてみて'},
 {s:23.2,d:4.84,who:'店',txt:'買う前に、メモリ・保存容量・端子。\nこの3つを確認しとこ'}];
LINES.forEach(l=>l.e=l.s+l.d);
(async()=>{const mode=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(L=>{LINES=L},LINES);await p.evaluate(()=>document.fonts.ready);
 if(mode==='test'){for(const t of [1,2.8,4.2,6.5,10,13.5,17,20,25.8,28.5]){await p.evaluate(t=>render(t),t);await p.screenshot({path:`test_${t}.png`});}}
 else{fs.mkdirSync('frames',{recursive:true});const N=900;const start=+process.argv[3]||0,end=+process.argv[4]||N;
  for(let i=start;i<end;i++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.png`});}}
 await b.close();})();
