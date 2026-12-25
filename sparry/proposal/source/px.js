// PowerPoint helpers in the website's style: speech-bubble cards, theme colours, short markup.
const pptxgen = require('pptxgenjs'), React = require('react'), { renderToStaticMarkup } = require('react-dom/server'), sharp = require('sharp');
const K = require('./lib'), { C, fs } = K, SRC = require('./refs'), lu = require('react-icons/lu');
const THEME = { name: 'Sparry', headFontFace: 'Be Vietnam Pro', bodyFontFace: 'Be Vietnam Pro', colors: { dk1: C.navy, lt1: C.white, dk2: C.ink2, lt2: C.mist, accent1: C.indigo, accent2: C.coral, accent3: C.yellow, accent4: C.t1, accent5: C.t2, accent6: C.t3, hlink: C.indigo, folHlink: C.ink2 } };
const Q = { navy: 'tx1', white: 'bg1', ink2: 'tx2', mist: 'bg2', indigo: 'accent1', coral: 'accent2', yellow: 'accent3', t1: 'accent4', t2: 'accent5', t3: 'accent6', soft: '6F7193', p2: C.p2, p3: C.p3, mut: C.mut, mut2: C.mut2, onind: 'E3E4FF', line: C.line };
// same source numbers as the written proposal
const ORDER = ['hn', 'wac', 'sv', 'hepi', 'uk', 'pisa', 'pnas', 'plos', 'hai', 'gv', 'tw', 'disc', 'viva', 'vp', 'dtu', 'mona', 'nyu', 'vnpt', 'stt', 'biu', 'nl', 'price', 'tt49', 'lsvn', 'law134', 'qd33', 'nd142', 'nd356', 'nd392'];
const no = k => { const i = ORDER.indexOf(k.trim()); if (i < 0) throw new Error('source ' + k); return i + 1 };
const R0 = .3, T0 = .09, BUB = [R0, R0, R0, T0], ANS = [R0, R0, T0, R0];
const pts = (w, h, r) => { const [a, b, c, d] = r, P = [{ x: a, y: 0, moveTo: true }, { x: w - b, y: 0 }], arc = (x, y, q, st) => q && P.push({ x, y, curve: { type: 'arc', hR: q, wR: q, stAng: st, swAng: 90 } }); arc(w, b, b, 270); P.push({ x: w, y: h - c }); arc(w - c, h, c, 0); P.push({ x: d, y: h }); arc(0, h - d, d, 90); P.push({ x: 0, y: a }); arc(a, 0, a, 180); P.push({ close: true }); return P };
let LANG = 'vi-VN', TR = -.018;
const setLang = l => { LANG = l === 'vi' ? 'vi-VN' : 'en-US' };
const rich = (t, base, o = {}) => { const out = []; let br = false; for (const q of String(t).split(/(\*\*.+?\*\*|==.+?==|\{\{.+?\}\}|\|)/)) { if (!q) continue; if (q === '|') { br = true; continue } let m, text = q; const opt = { ...base }; if ((m = q.match(/^\*\*(.+)\*\*$/))) { text = m[1]; opt.bold = true; if (o.hot) opt.color = o.hot } else if ((m = q.match(/^==(.+)==$/))) { text = '\u00a0' + m[1] + '\u00a0'; opt.bold = true; opt.highlight = Q.yellow; opt.color = Q.navy } else if ((m = q.match(/^\{\{(.+)\}\}$/))) { text = m[1].split(',').map(no).join(', '); opt.superscript = true; opt.bold = true; opt.color = o.refc || Q.indigo } if (br) { opt.softBreakBefore = true; br = false } out.push({ text, options: opt }) } if (!out.length) out.push({ text: '\u00a0', options: { ...base } }); return out };
// one paragraph -> runs
const p = (t, o = {}) => { const size = o.size || 14, base = { fontSize: size, color: o.color || Q.navy, lang: LANG, charSpacing: +(size * (o.track ?? (size > 26 ? -.035 : size > 15 ? -.022 : TR))).toFixed(2) }; if (o.bold) base.bold = true; const runs = rich(t, base, o); const pr = { lineSpacing: o.line || +(size * (size > 26 ? 1.12 : size > 15 ? 1.26 : 1.36)).toFixed(1) }; if (o.after) pr.paraSpaceAfter = o.after; if (o.before) pr.paraSpaceBefore = o.before; if (o.align) pr.align = o.align; runs.forEach(r => Object.assign(r.options, pr)); if (o.bullet) runs[0].options.bullet = { indent: o.bullet === true ? 12 : o.bullet }; else runs[0].options.bullet = false; runs[runs.length - 1].options.breakLine = true; return runs };
const flat = a => { const r = a.flat(9); if (r.length) delete r[r.length - 1].options.breakLine; return r };
const pt = v => v * 72;
let n = 0; const nm = (o, d) => o.name || `${d} ${++n}`;
const box = (s, x, y, w, h, fill, r = BUB, o = {}) => s.addShape('custGeom', { x, y, w, h, points: pts(w, h, r), ...(fill ? { fill: { color: fill, ...(o.alpha ? { transparency: o.alpha } : {}) } } : {}), ...(o.line ? { line: { color: o.line, width: o.lw || 1 } } : {}), objectName: nm(o, 'Shape') });
const card = (s, x, y, w, h, fill, paras, o = {}) => { const [l, t, r, b] = o.pad || [.26, .22, .22, .16]; return s.addText(flat(paras), { shape: 'custGeom', points: pts(w, h, o.r || BUB), x, y, w, h, fill: { color: fill }, ...(o.line ? { line: { color: o.line, width: o.lw || 1 } } : {}), margin: [pt(l), pt(r), pt(b), pt(t)], valign: o.valign || 'top', align: o.align || 'left', objectName: nm(o, 'Card') }) };
const txt = (s, paras, x, y, w, h, o = {}) => s.addText(flat(paras), { x, y, w, h, isTextBox: true, margin: 0, valign: o.valign || 'top', align: o.align || 'left', objectName: nm(o, 'Text'), ...(o.rotate ? { rotate: o.rotate } : {}) });
const D = K.R + '/art/deck/', pic = (s, f, x, y, w, h, alt) => s.addImage({ path: f.includes('/') ? f : D + f + '.png', x, y, w, h, altText: alt || '', objectName: `Picture ${++n}` });
const IC = {}; const icon = async (I, color) => { const k = I.name + color; if (!IC[k]) IC[k] = 'image/png;base64,' + (await sharp(Buffer.from(renderToStaticMarkup(React.createElement(I, { color: '#' + color, size: 256, strokeWidth: 2 })))).resize(256, 256).png().toBuffer()).toString('base64'); return IC[k] };
const ico = async (s, I, x, y, sz = .32, color = C.navy) => s.addImage({ data: await icon(I, color), x, y, w: sz, h: sz, altText: '', objectName: `Icon ${++n}` });
const line = (s, x1, y1, x2, y2, color, width = 1, o = {}) => s.addShape('line', { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipV: (x2 - x1) * (y2 - y1) < 0, line: { color, width, ...(o.arrow ? { endArrowType: 'triangle' } : {}), ...(o.dash ? { dashType: 'sysDot' } : {}) }, objectName: `Line ${++n}` });
const path = (s, x, y, w, h, P, color, width) => s.addShape('custGeom', { x, y, w, h, points: P, line: { color, width }, objectName: `Curve ${++n}` });
const star5 = (s, x, y, sz, fill, o = {}) => { const P = K.starPts.split(' ').map(q => q.split(',').map(v => v / 100 * sz)); return s.addShape('custGeom', { x, y, w: sz, h: sz, points: [...P.map((q, i) => ({ x: q[0], y: q[1], ...(i ? {} : { moveTo: true }) })), { close: true }], fill: { color: fill }, line: { color: fill, width: sz * 5 }, ...(o.rotate ? { rotate: o.rotate } : {}), objectName: `Star ${++n}` }) };
const chev = (s, x, y, sz, color, w = 2) => path(s, x, y, sz * .5, sz, [{ x: 0, y: 0, moveTo: true }, { x: sz * .5, y: sz / 2 }, { x: 0, y: sz }], color, w);

function layouts(pres, foot) {
  const logo = (v, x = 11.85) => ({ image: { path: D + 'logo_' + v + '.png', x, y: .45, w: .88, h: .88 * 48 / 143 } });
  const mk = (title, bg, o) => {
    const ink = o.ink || Q.navy, sub = o.sub || Q.soft, bf = o.bub || Q.yellow, bt = o.bubInk || Q.navy;
    const ph = (name, type, x, y, w, h, q) => ({ placeholder: { options: { name, type, x, y, w, h, margin: 0, align: 'left', valign: 'top', color: ink, ...q }, text: '' } });
    pres.defineSlideMaster({ title, background: { color: bg }, objects: [...(o.back || []),
      { text: { text: '', options: { shape: 'custGeom', points: pts(.56, .36, [.17, .17, .17, .04]), x: .6, y: .42, w: .56, h: .36, fill: { color: bf } } } },
      ph('num', 'body', .6, .42, .56, .36, { fontSize: 12, bold: true, align: 'center', valign: 'middle', color: bt }),
      ph('kick', 'body', 1.3, .42, 5, .36, { fontSize: 12, bold: true, valign: 'middle', color: ink }),
      ph('title', 'title', .6, .92, o.tw || 11.1, o.th || .62, { fontSize: 32, bold: true, charSpacing: -1, lineSpacing: 37 }),
      ph('src', 'body', o.sx || .6, 6.96, o.sw || 11.3, .3, { fontSize: 10, color: sub, valign: 'middle' }), logo(o.logo || 'n')],
      slideNumber: { x: 12.03, y: 6.96, w: .7, h: .3, fontSize: 10, bold: true, color: sub === Q.soft ? Q.navy : ink, align: 'right', valign: 'middle', margin: 0 } });
  };
  const pan = (x, y, w, h, fill, art) => [{ text: { text: '', options: { shape: 'custGeom', points: pts(w, h, [.67, .67, .67, .12]), x, y, w, h, fill: { color: fill } } } }, ...(art ? [{ image: { path: D + art + '.png', x, y, w, h } }] : [])];
  pres.defineSlideMaster({ title: 'COVER', background: { color: Q.white }, objects: [...pan(.25, .25, 8.35, 4.6, Q.indigo), { image: { path: D + 'logo_w.png', x: .85, y: .72, w: 1.55, h: 1.55 * 48 / 143 } },
    { placeholder: { options: { name: 'title', type: 'title', x: .82, y: 1.5, w: 7.6, h: 1.15, margin: 0, fontSize: 76, bold: true, color: Q.white, charSpacing: -3.2, align: 'left', valign: 'middle' }, text: '' } },
    { placeholder: { options: { name: 'sub', type: 'body', x: .85, y: 5.36, w: 7.6, h: .85, margin: 0, fontSize: 21, bold: true, color: Q.navy, charSpacing: -.5, lineSpacing: 27, align: 'left', valign: 'top' }, text: '' } }] });
  mk('LIGHT', Q.white, {}); mk('LIGHT2', Q.white, { th: 1.1 }); mk('MIST', Q.mist, {}); mk('LAVENDER', Q.t1, { sub: Q.ink2 });
  mk('NAVY', Q.navy, { ink: Q.white, sub: Q.mut, logo: 'w' });
  mk('INDIGO', Q.indigo, { ink: Q.white, sub: Q.onind, logo: 'w', back: [{ image: { path: D + 'o_ind.png', x: 0, y: 0, w: 13.333, h: 7.5 } }] });
  mk('NAVYTOP', Q.white, { ink: Q.white, logo: 'w', th: 1.1, back: pan(.25, .25, 12.833, 4.05, Q.navy, 'o_navy') });
  mk('CORALSIDE', Q.white, { tw: 4.1, th: 1.7, sx: 5.4, sw: 6.5, back: pan(.25, .25, 4.75, 7, Q.coral, 'o_cor') });
  mk('YELLOWSIDE', Q.white, { tw: 4.5, th: 1.7, bub: Q.navy, bubInk: Q.white, sx: 5.75, sw: 6.25, back: pan(.25, .25, 5.1, 7, Q.yellow, 'o_yel') });
}
module.exports = { pptxgen, THEME, Q, C, K, fs, SRC, ORDER, no, BUB, ANS, pts, setLang, rich, p, flat, box, card, txt, pic, ico, line, path, star5, chev, layouts, lu, D };
