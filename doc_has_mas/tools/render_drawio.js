// Render .drawio files to PNG with the official draw.io viewer engine (viewer-static.min.js),
// loaded locally in headless Chromium. Usage: node render_drawio.js <viewer.js> <file.drawio>...
const {chromium} = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const [viewer, ...files] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({deviceScaleFactor: 2, viewport: {width: 2400, height: 2000}});
  const html = path.join(path.dirname(path.resolve(viewer)), '_render.html');
  fs.writeFileSync(html, `<html><head><meta charset="utf-8"><style>body{margin:0;background:#fff}</style>
<script>window.DRAWIO_BASE_URL='.';window.STENCIL_PATH='stencils';window.mxLoadResources=false;</script>
<script src="${path.basename(viewer)}"></script></head><body><div id="g"></div></body></html>`);
  for (const f of files) {
    const xml = fs.readFileSync(f, 'utf8');
    await page.goto('file://' + html);
    await page.waitForFunction(() => typeof GraphViewer !== 'undefined');
    await page.evaluate((xml) => {
      const div = document.getElementById('g');
      div.setAttribute('data-mxgraph', JSON.stringify({xml, highlight: 'none', nav: false,
        toolbar: '', border: 10, resize: false, lightbox: false}));
      div.className = 'mxgraph';
      GraphViewer.processElements();
    }, xml);
    await page.waitForSelector('#g svg', {timeout: 20000});
    await page.waitForTimeout(300);
    const el = await page.$('#g svg');
    const out = f.replace(/\.drawio$/, '.png');
    await el.screenshot({path: out});
    console.log('rendered', out);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
