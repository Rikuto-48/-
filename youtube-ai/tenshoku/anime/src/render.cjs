const {chromium}=require('playwright');const fs=require('fs');
const L=JSON.parse(fs.readFileSync(__dirname+'/timeline.json'));const V=JSON.parse(fs.readFileSync(__dirname+'/visemes.json'));
(async()=>{const mode=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(([L,V])=>{LINES=L.lines;VIS=V;window.TA=L.ta},[L,V]);await p.evaluate(()=>document.fonts.ready);
 if(mode==='test'){for(const t of process.argv.slice(3).map(Number)){await p.evaluate(t=>render(t),t);await p.screenshot({path:`test_${t}.png`});}}
 else{fs.mkdirSync('frames',{recursive:true});const start=+process.argv[3],end=+process.argv[4];
  for(let i=start;i<end;i++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.png`});}}
 await b.close();})();
