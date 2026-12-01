const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const errs=[];
  const [,, url, out, w, h] = process.argv;
  const ctx = await b.newContext({viewport:{width:+w,height:+h}, locale:'es-MX'});
  const pg = await ctx.newPage(); pg.on('pageerror', e=>errs.push(e.message));
  await pg.goto(url, {waitUntil:'load', timeout:60000}); await pg.waitForTimeout(2500);
  await pg.screenshot({path: out});
  console.log(pg.url(), 'errors:', errs.length?errs:'none',
    'css ok:', await pg.evaluate(()=>getComputedStyle(document.body).backgroundColor),
    'imgs broken:', await pg.evaluate(()=>[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.getAttribute('loading')!=='lazy').length));
  await b.close();
})();
