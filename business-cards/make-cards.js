// Generates print-ready business cards for Sai Lelevier (9 x 5 cm + 3 mm bleed) as PDF + PNG previews.
const fs = require('fs');
const path = require('path');
const QRCode = require('qrcode');
const { chromium } = require('playwright');

const HERE = __dirname;
const OUT = process.argv[2];
const URL = 'https://www.sailelevier.com';
const font = f => 'file://' + path.join(HERE, 'node_modules/@fontsource', f);
const perla = 'file://' + path.join(HERE, 'perla-print.jpg');

const W = 9, H = 5, B = 0.3; // cm: trim size and bleed
const PW = W + 2 * B, PH = H + 2 * B;

const css = `
@font-face{font-family:Italiana;src:url(${font('italiana/files/italiana-latin-400-normal.woff2')})}
@font-face{font-family:'DM Sans';font-weight:400;src:url(${font('dm-sans/files/dm-sans-latin-400-normal.woff2')})}
@font-face{font-family:'DM Sans';font-weight:500;src:url(${font('dm-sans/files/dm-sans-latin-500-normal.woff2')})}
@font-face{font-family:Cormorant;font-style:italic;font-weight:400;src:url(${font('cormorant-garamond/files/cormorant-garamond-latin-400-italic.woff2')})}
@page{size:${PW}cm ${PH}cm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#0e0d0b;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.card{position:relative;width:${PW}cm;height:${PH}cm;overflow:hidden;break-after:page;font-family:'DM Sans',sans-serif;color:#f3efe7}
.card:last-child{break-after:auto}
/* safe area: 3 mm inside the trim line */
.safe{position:absolute;left:${B + 0.35}cm;right:${B + 0.35}cm;top:${B + 0.35}cm;bottom:${B + 0.35}cm}
.gold{color:#c9a96e}
.name{font-family:Italiana,serif;font-weight:400;line-height:.92;letter-spacing:.02em}
.cap{font-size:5.6pt;letter-spacing:.32em;text-transform:uppercase;font-weight:500}
.rule{height:.5pt;background:#c9a96e;opacity:.8}
.qrbox{background:#f3efe7;display:grid;place-items:center}
.qrbox svg{display:block;width:100%;height:100%}
.contact{display:grid;gap:.13cm;font-size:6.6pt;letter-spacing:.03em;color:#d9d3c7}
.contact b{display:block;font-weight:500;font-size:4.9pt;letter-spacing:.26em;text-transform:uppercase;color:#c9a96e;margin-bottom:.02cm}
`;

async function main() {
  const qrDark = await QRCode.toString(URL, { type: 'svg', errorCorrectionLevel: 'Q', margin: 0, color: { dark: '#0e0d0bff', light: '#00000000' } });

  const contact = `
    <div class="contact">
      <div><b>WhatsApp</b>+52 662 196 0702</div>
      <div><b>Instagram</b>@sailelevier</div>
      <div><b>Web</b>sailelevier.com</div>
    </div>`;

  // ---------- Design 1: "La Perla" (artwork front, dark back) ----------
  const perlaFront = `
  <section class="card">
    <div style="position:absolute;inset:0;background:url(${perla}) right 0 top 30%/62% auto no-repeat,#0e0d0b"></div>
    <div style="position:absolute;inset:0;background:linear-gradient(90deg,#0e0d0b 41%,rgba(14,13,11,.7) 51%,rgba(14,13,11,.2) 64%,rgba(14,13,11,0) 76%)"></div>
    <div class="safe" style="display:flex;flex-direction:column;justify-content:center;gap:.26cm">
      <div class="cap gold">Artista plástica</div>
      <div class="name" style="font-size:25pt">Sai<br>Lelevier</div>
      <div class="rule" style="width:.9cm"></div>
      <div style="font:italic 400 8pt Cormorant,serif;color:#d9d3c7">Retrato · figura · símbolo</div>
    </div>
  </section>`;
  const perlaBack = `
  <section class="card">
    <div class="safe" style="display:grid;grid-template-columns:1fr auto;align-items:center;gap:.5cm">
      <div style="display:grid;gap:.32cm">
        <div class="name" style="font-size:12pt;letter-spacing:.14em">SAI LELEVIER</div>
        ${contact}
        <div class="cap" style="color:#a49d90;font-size:4.9pt">Hermosillo · Sonora · México</div>
      </div>
      <div style="display:grid;justify-items:center;gap:.14cm">
        <div class="qrbox" style="width:2.55cm;height:2.55cm;padding:.3cm">${qrDark}</div>
        <div class="cap gold" style="font-size:4.6pt;letter-spacing:.24em">Ver obra · View work</div>
      </div>
    </div>
  </section>`;

  // ---------- Design 2: "Minimal" (typographic dark front, light back) ----------
  const minFront = `
  <section class="card" style="background:radial-gradient(ellipse at 50% 120%,rgba(201,169,110,.16),transparent 60%),#0e0d0b">
    <div class="safe" style="display:grid;place-items:center;text-align:center">
      <div style="display:grid;justify-items:center;gap:.3cm">
        <div class="name" style="font-size:19pt;letter-spacing:.2em;padding-left:.2em">SAI LELEVIER</div>
        <div class="rule" style="width:1.1cm"></div>
        <div class="cap gold">Artista plástica · Visual artist</div>
      </div>
    </div>
  </section>`;
  const minBack = `
  <section class="card" style="background:#f3efe7;color:#0e0d0b">
    <div class="safe" style="display:grid;grid-template-columns:auto 1fr;align-items:center;gap:.55cm">
      <div style="display:grid;justify-items:center;gap:.14cm">
        <div style="width:2.35cm;height:2.35cm">${qrDark}</div>
        <div class="cap" style="font-size:4.6pt;letter-spacing:.24em;color:#8a6d3b">sailelevier.com</div>
      </div>
      <div style="display:grid;gap:.3cm">
        <div style="font:italic 400 9.5pt/1.15 Cormorant,serif;color:#3a352c">«La pintura abre un espacio donde la identidad, la imaginación y la emoción se encuentran»</div>
        <div class="contact" style="color:#2a2620">
          <div><b style="color:#8a6d3b">WhatsApp</b>+52 662 196 0702</div>
          <div><b style="color:#8a6d3b">Instagram</b>@sailelevier</div>
        </div>
      </div>
    </div>
  </section>`;

  // ---------- Design 3: one side, black ink only on white ----------
  const qrBlack = await QRCode.toString(URL, { type: 'svg', errorCorrectionLevel: 'Q', margin: 0, color: { dark: '#000000ff', light: '#00000000' } });
  const bw = `
  <section class="card" style="background:#fff;color:#000">
    <div class="safe" style="display:grid;grid-template-columns:1fr auto;align-items:center;gap:.5cm">
      <div style="display:grid;gap:.22cm">
        <div>
          <div class="name" style="font-size:14pt;letter-spacing:.14em;white-space:nowrap">SAI LELEVIER</div>
          <div class="cap" style="margin-top:.12cm;color:#000;letter-spacing:.2em;white-space:nowrap">Artista plástica · Visual artist</div>
        </div>
        <div style="height:.5pt;width:1cm;background:#000"></div>
        <div class="contact" style="color:#000">
          <div><b style="color:#000">WhatsApp</b>+52 662 196 0702</div>
          <div><b style="color:#000">Instagram</b>@sailelevier</div>
          <div><b style="color:#000">Web</b>sailelevier.com</div>
        </div>
        <div class="cap" style="font-size:4.9pt;color:#000">Hermosillo · Sonora · México</div>
      </div>
      <div style="display:grid;justify-items:center;gap:.16cm">
        <div style="width:2.2cm;height:2.2cm">${qrBlack}</div>
        <div class="cap" style="font-size:4.6pt;letter-spacing:.24em;color:#000">Ver obra · View work</div>
      </div>
    </div>
  </section>`;

  // English version of design 3
  const bwEn = bw
    .replace('Artista plástica · Visual artist', 'Artist · Academy · Gallery')
    .replace('<b style="color:#000">WhatsApp</b>', '<b style="color:#000">Phone</b>')
    .replace('Hermosillo · Sonora · México', 'Hermosillo · Sonora · Mexico')
    .replace('Ver obra · View work', 'View work');
  for (const t of ['Artist · Academy · Gallery', '>Phone<', 'Sonora · Mexico<', '>View work<'])
    if (!bwEn.includes(t)) throw new Error('English card text not applied: ' + t);

  const designs = { 'tarjeta-la-perla': [perlaFront, perlaBack], 'tarjeta-minimal': [minFront, minBack], 'tarjeta-blanco-negro': [bw], 'business-card-bw-en': [bwEn] };
  const browser = await chromium.launch();
  fs.mkdirSync(OUT, { recursive: true });
  for (const [name, sides] of Object.entries(designs)) {
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${sides.join('')}</body></html>`;
    const file = path.join(HERE, name + '.html');
    fs.writeFileSync(file, html);
    const page = await browser.newPage({ deviceScaleFactor: 4 });
    await page.goto('file://' + file);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.pdf({ path: path.join(OUT, name + '.pdf'), width: PW + 'cm', height: PH + 'cm', printBackground: true, preferCSSPageSize: true });
    // trimmed previews (what the cut card looks like)
    const cards = await page.$$('.card');
    const pxPerCm = 96 / 2.54;
    for (const [i, el] of cards.entries()) {
      const box = await el.boundingBox();
      const suffix = cards.length === 1 ? '' : i ? '-reverso' : '-frente';
      await page.screenshot({ path: path.join(OUT, `${name}${suffix}.png`),
        clip: { x: box.x + B * pxPerCm, y: box.y + B * pxPerCm, width: W * pxPerCm, height: H * pxPerCm } });
    }
    await page.close();
  }
  await browser.close();
}
main().catch(e => { console.error(e); process.exit(1); });
