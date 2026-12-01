const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const [,, page, w, h, loc, out] = process.argv;
  const ctx = await b.newContext({viewport:{width:+w,height:+h}, locale:loc, deviceScaleFactor:1});
  const pg = await ctx.newPage();
  pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto('http://localhost:8765/'+page, {waitUntil:'load'});
  const H = await pg.evaluate(()=>document.body.scrollHeight);
  for (let y=0; y<H; y+= +h/2) { await pg.evaluate(y=>scrollTo(0,y), y); await pg.waitForTimeout(250); }
  await pg.waitForTimeout(1500);
  await pg.evaluate(()=>{document.querySelectorAll('[data-reveal],[data-split],.series>div').forEach(e=>e.classList.add('in'));scrollTo(0,0)});
  await pg.waitForTimeout(1600);
  await pg.screenshot({path:out, fullPage:true});
  await b.close();
})();
