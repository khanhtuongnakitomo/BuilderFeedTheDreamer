// Artwork for the slides (transparent PNG, inches). node art2.js
const { chromium } = require('playwright-core'), sharp = require('sharp');
const K = require('./lib'), { fs, fileUrl, crestStar, crestFeathers, starPts, starry, parry } = K;
const A = {}, add = (n, w, h, html) => { A[n] = `<div class="art" data-n="${n}" style="width:${w}in;height:${h}in">${html}</div>` };
const crest = (svg, cx, cy, s, ex = '') => `<div class="abs" style="left:${cx - s / 2}in;top:${cy - s / 2}in;width:${s}in;height:${s}in;${ex}">${svg.replace('<svg', '<svg style="width:100%;height:100%;display:block"')}</div>`;
const img = (src, x, y, w) => `<img class="abs" src="${fileUrl(src)}" style="left:${x}in;top:${y}in;width:${w}in">`;
const pan = (bg, r, inner) => `<div class="abs" style="inset:0;background:${bg};border-radius:${r};overflow:hidden">${inner}</div>`;
add('c_star', 4.23, 3.4, pan('#e6e7f8', '.72in .72in .72in .12in', crest(crestStar('#d3d4f2', '#c3c4ed'), 2.12, 1.75, 5.2) + img(starry(23), .52, .2, 3.3)));
add('c_par', 4.23, 3.4, pan('#ffe3da', '.72in .72in .12in .72in', crest(crestFeathers('#ffdbd0', '#ffd4c7', '#fff0eb', '#ffc8b9', '#ffd583'), 2.12, 1.75, 5.2) + img(parry(20), .5, .22, 3.3)));
add('o_navy', 12.833, 4.05, pan('transparent', '.67in .67in .67in .12in', crest(crestStar('#2a2c5f', '#34366f'), 10.7, 1.3, 6.6)));
add('o_ind', 13.333, 7.5, crest(crestStar('#5d60ce', '#696cd4'), 11.9, .9, 7.4));
add('o_cor', 4.75, 7, pan('transparent', '.67in .67in .67in .12in', crest(crestFeathers('#ff9478', '#ff9a80', '#ff8a6b', '#ffab95', '#ffc93c'), 2.5, 5.2, 6.4)));
add('o_yel', 5.1, 7, pan('transparent', '.67in .67in .67in .12in', crest(crestStar('#ffd159', '#f7bd2b'), 4.5, 1.1, 6)));
add('o_band', 12.133, 1, pan('transparent', '.36in .36in .09in .36in', crest(crestStar('#5f62cf', '#6e71d6'), 9.4, .5, 4.6)));
{ let s = '', a = 11; const rnd = () => (a = (a * 16807) % 2147483647) / 2147483647, N = 1500, c = 2.3, r = 1.95;
  for (let i = 0; i < N; i++) { const t = rnd() * Math.PI * 2, q = r + (rnd() + rnd() - 1) * .17, d = .012 + rnd() * .034, g = (t * 180 / Math.PI + 360) % 360, k = g > 262 && g < 298 ? '#ff8a6b' : rnd() > .94 ? '#fff' : '#ffc93c'; s += `<circle cx="${(c + q * Math.cos(t)).toFixed(3)}" cy="${(c + q * Math.sin(t)).toFixed(3)}" r="${d.toFixed(3)}" fill="${k}"/>` }
  add('ring', 4.6, 4.6, `<svg viewBox="0 0 4.6 4.6" style="width:100%;height:100%">${s}</svg>`); }
(async () => {
  const d = K.R + '/art/deck'; fs.mkdirSync(d, { recursive: true }); const f = d + '/a.html';
  fs.writeFileSync(f, `<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{background:transparent;width:14in}.art{position:relative;margin:0 0 .3in;overflow:hidden}.abs{position:absolute}</style><body>${Object.values(A).join('\n')}`);
  const b = await chromium.launch({ channel: 'msedge' });
  await Promise.all([0, 1, 2].map(async k => { const c = await b.newContext({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 2 }), g = await c.newPage(); await g.goto(fileUrl(f)); for (const n of Object.keys(A).filter((_, i) => i % 3 === k)) await g.locator(`[data-n="${n}"]`).screenshot({ path: `${d}/${n}.png`, omitBackground: true }); await c.close() })); await b.close();
  for (const [n, f2] of [['starry23', starry(23)], ['starry48', starry(48)], ['starry00', starry(0)], ['parry20', parry(20)], ['parry22', parry(22)], ['parry10', parry(10)]]) await sharp(f2).trim().png().toFile(`${d}/${n}.png`);
  for (const l of ['vi', 'en']) for (const [n, w] of [['R', 1900], ['T', 1900], ['G', 1900]]) await sharp(`${K.R}/assets/cap/${n}_${l}.png`).resize({ width: w }).png({ compressionLevel: 9 }).toFile(`${d}/${n}_${l}.png`);
  for (const [n, c, s] of [['logo_n', '#1f2151', '#ffc93c'], ['logo_w', '#ffffff', '#ffc93c'], ['logo_y', '#1f2151', '#ffffff']]) await sharp(Buffer.from(K.logo(c, s)), { density: 500 }).resize({ width: 700 }).png().toFile(`${d}/${n}.png`);
  console.log(fs.readdirSync(d).length, 'files');
})();
