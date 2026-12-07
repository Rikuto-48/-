const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:+process.argv[3]||1600,height:+process.argv[4]||1100}});
p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+process.cwd()+'/'+process.argv[2]);await p.waitForTimeout(300);await p.screenshot({path:process.argv[5]||'shot.png'});await b.close();})();
