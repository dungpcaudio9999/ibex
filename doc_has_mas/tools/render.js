const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const dir=process.argv[2];const b=await chromium.launch();const pg=await b.newPage({deviceScaleFactor:2});
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.svg'))){const svg=fs.readFileSync(path.join(dir,f),'utf8');
const m=svg.match(/width="(\d+)" height="(\d+)"/);await pg.setViewportSize({width:+m[1],height:+m[2]});
await pg.setContent(`<html><body style="margin:0">${svg}</body></html>`);await pg.screenshot({path:path.join(dir,f.replace('.svg','.png'))});}
await b.close();})();
