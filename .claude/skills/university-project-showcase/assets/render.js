const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:Number(process.argv[2]||2)});
for(const f of process.argv.slice(3)){await p.goto('file://'+path.resolve(f));await p.waitForTimeout(150);
await p.screenshot({path:f.replace(/\.html$/,'.png')});console.log('rendered',f);}await b.close();})();
