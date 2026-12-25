// Word helpers: exact-height layout, rounded cards behind real text, hairline tables
const D = require('docx'), sharp = require('sharp'), React = require('react'), { renderToStaticMarkup } = require('react-dom/server');
const K = require('./lib'); const { C, rr, DXA, starPts } = K;
const FONT = 'Be Vietnam Pro', px = v => v / 25.4 * 96;
const X = D.LineRuleType.EXACT, none = { style: D.BorderStyle.NONE, size: 0, color: 'auto' };
const noB = { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none };
let idn = 100;
// inline markup: **bold**, ==highlight==, {{1,2}} source numbers, <<tag>> small label
function runs(t, o = {}) {
  const out = []; const base = { font: FONT, size: Math.round((o.size || 10.5) * 2), color: o.color || C.navy, bold: o.bold, characterSpacing: Math.round((o.track ?? -.1) * 20) };
  for (const m of String(t).split(/(\*\*.+?\*\*|==.+?==|\{\{[\d, ]+\}\}|<<.+?>>|\|)/)) {
    if (!m) continue; if (m === '|') { out.push(new D.TextRun({ break: 1 })); continue }
    if (m.startsWith('**')) out.push(new D.TextRun({ ...base, bold: true, text: m.slice(2, -2) }));
    else if (m.startsWith('==')) out.push(new D.TextRun({ ...base, bold: true, color: C.navy, text: m.slice(2, -2), shading: { type: D.ShadingType.CLEAR, color: 'auto', fill: C.yellow } }));
    else if (m.startsWith('<<')) out.push(new D.TextRun({ ...base, bold: true, size: 15, color: C.navy, text: '\u00a0' + m.slice(2, -2).replace(/ /g, '\u00a0') + '\u00a0', shading: { type: D.ShadingType.CLEAR, color: 'auto', fill: o.tag || C.t3 } }));
    else if (m.startsWith('{{')) { const ns = m.slice(2, -2).split(','); ns.forEach((n, i) => { if (i) out.push(new D.TextRun({ ...base, superScript: true, text: ',\u00a0', bold: false })); out.push(new D.InternalHyperlink({ anchor: 'ref' + n.trim(), children: [new D.TextRun({ ...base, bold: true, superScript: true, color: o.ref || (o.color && o.color !== C.navy && o.color !== C.ink2 ? o.color : C.indigo), text: n.trim() })] })) }) }
    else out.push(new D.TextRun({ ...base, text: m }));
  } return out;
}
const p = (t, o = {}) => new D.Paragraph({ children: Array.isArray(t) ? t : runs(t, o), alignment: o.align, keepNext: o.keep, keepLines: true, heading: o.heading, indent: o.indent, tabStops: o.tabs, pageBreakBefore: o.pb, numbering: o.num,
  spacing: { before: Math.round((o.before || 0) * 20), after: Math.round((o.after ?? 6) * 20), line: Math.round((o.line || (o.size || 10.5) * 1.476) * 20), lineRule: X }, widowControl: true });
const sp = (h, o = {}) => new D.Paragraph({ children: [], keepNext: o.keep, spacing: { before: 0, after: 0, line: Math.max(20, Math.round(h * 56.6929)), lineRule: X } });
const h2 = (t, o = {}) => p(t, { size: 17, line: 22, bold: true, track: -.4, before: 0, after: 5, keep: true, heading: D.HeadingLevel.HEADING_2, ...o });
const h3 = (t, o = {}) => p(t, { size: 12, line: 16, bold: true, track: -.25, after: 3, keep: true, heading: D.HeadingLevel.HEADING_3, ...o });
const small = (t, o = {}) => p(t, { size: 8.8, line: 12.8, color: C.ink2, after: 4, ...o });
const cap = (t, o = {}) => p(t, { size: 8.6, line: 12.4, color: C.ink2, before: 4, after: 0, ...o });
const bullet = (t, o = {}) => p(t, { after: 3, num: { reference: o.on ? 'dotw' : 'dot', level: 0 }, ...o });
const alt = (name, d) => ({ name, title: name, description: d || name });
// picture floating behind the text
const back = (data, w, h, o = {}) => new D.ImageRun({ type: 'png', data, transformation: { width: px(w), height: px(h) }, altText: alt(o.name || 'Nền', o.alt || (o.name || 'Nền trang trí')),
  floating: { zIndex: 251658240 + (o.z || idn++) * 1024, behindDocument: true, allowOverlap: true, lockAnchor: true, layoutInCell: true, wrap: { type: D.TextWrappingType.NONE },
    horizontalPosition: { relative: o.page ? D.HorizontalPositionRelativeFrom.PAGE : D.HorizontalPositionRelativeFrom.COLUMN, offset: K.EMU(o.x || 0) },
    verticalPosition: { relative: o.page ? D.VerticalPositionRelativeFrom.PAGE : D.VerticalPositionRelativeFrom.PARAGRAPH, offset: K.EMU(o.y || 0) + (o.page ? 0 : 12700) } } });
const anchor = kids => new D.Paragraph({ children: kids, keepNext: true, spacing: { before: 0, after: 0, line: 20, lineRule: X } });
const pic = (data, w, h, d, o = {}) => new D.Paragraph({ alignment: o.align, keepNext: o.keep, spacing: { before: 0, after: 0, line: 240, lineRule: D.LineRuleType.AUTO }, children: [new D.ImageRun({ type: 'png', data, transformation: { width: px(w), height: px(h) }, altText: alt(o.name || 'Hình', d) })] });
const icon = (I, x, y, s, color) => renderToStaticMarkup(React.createElement(I, { size: 24, color: '#' + color })).replace(/currentColor/g, '#' + color).replace('<svg', `<svg x="${x}" y="${y}"`).replace(/height="24"/, `height="${s}"`).replace(/width="24"/, `width="${s}"`);
const star = (x, y, s, fill, rot = 0) => `<g transform="translate(${x} ${y}) scale(${s / 100}) rotate(${rot} 50 50)"><polygon points="${starPts}" fill="#${fill}" stroke="#${fill}" stroke-width="7" stroke-linejoin="round"/></g>`;
const svgPng = (w, h, body) => { const k = 300 / 25.4; return sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${Math.round(w * k)}" height="${Math.round(h * k)}" viewBox="0 0 ${w} ${h}">${body}</svg>`)).png({ compressionLevel: 9 }).toBuffer() };
const BUB = [8, 8, 8, 1.6], ANS = [8, 8, 1.6, 8];
// a row of rounded cards with real text on top
async function cards(cols, h, o = {}) {
  const gap = o.gap ?? 4; let x = 0; let body = ''; const cells = [], widths = [];
  cols.forEach((c, i) => {
    if (i) { widths.push(gap); cells.push(cell([sp(1)], { w: gap })); x += gap }
    if (c.fill) body += `<path d="${rr(x, 0, c.w, h, c.r || BUB)}" fill="#${c.fill}"/>`; if (c.art) body += `<g transform="translate(${x} 0)">${c.art}</g>`;
    widths.push(c.w); cells.push(cell(c.ch, { w: c.w, pad: c.pad || o.pad || [5, 5.5, 3, 5.5], v: c.v })); x += c.w;
  });
  let png = await svgPng(x, h, body);
  if (!o.clear) png = await sharp(png).flatten({ background: '#ffffff' }).png({ compressionLevel: 9 }).toBuffer();
  else { // keep card colours under the transparent corners, so no dark rim appears on a coloured panel
    let q = 0; const full = cols.map((c, i) => { const s = `<rect x="${q - gap / 2}" y="0" width="${c.w + gap}" height="${h}" fill="#${c.fill}"/>`; q += c.w + gap; return s }).join('');
    const rgb = await sharp(await svgPng(x, h, full)).flatten().removeAlpha().raw().toBuffer({ resolveWithObject: true }), al = await sharp(png).ensureAlpha().extractChannel(3).raw().toBuffer(); const n = rgb.info.width * rgb.info.height, out = Buffer.alloc(n * 4);
    for (let i = 0; i < n; i++) { out[i * 4] = rgb.data[i * 3]; out[i * 4 + 1] = rgb.data[i * 3 + 1]; out[i * 4 + 2] = rgb.data[i * 3 + 2]; out[i * 4 + 3] = al[i] } png = await sharp(out, { raw: { width: rgb.info.width, height: rgb.info.height, channels: 4 } }).png({ compressionLevel: 9 }).toBuffer();
  }
  return [anchor([back(png, x, h, { x: o.x || 0, z: o.z, name: 'Nền' })]), table(widths, [row(cells, h)], { indent: o.x })];
}
const cell = (ch, o = {}) => new D.TableCell({ children: ch, width: { size: DXA(o.w), type: D.WidthType.DXA }, borders: { top: none, bottom: none, left: none, right: none, ...o.b }, columnSpan: o.span, verticalAlign: o.v === 'center' ? D.VerticalAlignTable.CENTER : o.v === 'bottom' ? D.VerticalAlignTable.BOTTOM : D.VerticalAlignTable.TOP, shading: o.fill ? { type: D.ShadingType.CLEAR, color: 'auto', fill: o.fill } : undefined,
  margins: { marginUnitType: D.WidthType.DXA, top: DXA((o.pad || [0])[0] || 0), right: DXA((o.pad || [0, 0])[1] || 0), bottom: DXA((o.pad || [0, 0, 0])[2] || 0), left: DXA((o.pad || [0, 0, 0, 0])[3] || 0) } });
const row = (cells, h, o = {}) => new D.TableRow({ children: cells, cantSplit: true, tableHeader: o.head, height: h ? { value: DXA(h), rule: o.min ? D.HeightRule.ATLEAST : D.HeightRule.EXACT } : undefined });
const table = (widths, rows, o = {}) => new D.Table({ rows, columnWidths: widths.map(DXA), width: { size: widths.reduce((a, b) => a + DXA(b), 0), type: D.WidthType.DXA }, layout: D.TableLayoutType.FIXED, borders: noB, indent: { size: DXA(o.indent || 0), type: D.WidthType.DXA } });
// hairline table. cols: widths in mm; hot = index of highlighted column
function grid(widths, head, rows, o = {}) {
  const ln = (c, s = 4) => ({ style: D.BorderStyle.SINGLE, size: s, color: c }), S = o.size || 9.2, LN = o.line || S * 1.42, vp = o.vp ?? 1.7;
  const mk = (t, i, w, hd, last) => { const hot = o.hot === i; const parts = Array.isArray(t) ? t : [t]; return cell(parts.map((q, k) => p(q, { size: hd ? 8.4 : S, line: hd ? 11.8 : LN, bold: hd || (i === 0 && !o.plain), color: hot ? C.white : hd ? C.ink2 : (k && !hot ? C.ink2 : C.navy), after: 0, ref: hot ? C.white : undefined, align: o.align && o.align[i], tag: o.tag })), { w, fill: hot ? C.indigo : undefined, v: hd ? 'bottom' : o.v, pad: [hd ? 1.4 : vp, 2.2, hd ? 1.4 : vp, i === 0 && !hot ? 0 : 2.2], b: { bottom: hd ? ln(hot ? C.indigo : C.navy, 6) : last ? none : ln(hot ? '7A7DDB' : C.line) } }) };
  const R = []; if (head) R.push(row(head.map((t, i) => mk(t, i, widths[i], true)), 0, { head: true }));
  rows.forEach((r, ri) => R.push(row(r.map((t, i) => mk(t, i, widths[i], false, ri === rows.length - 1)), 0))); return table(widths, R, o);
}
module.exports = { D, FONT, X, none, runs, p, sp, h2, h3, small, cap, bullet, back, anchor, pic, icon, star, svgPng, cards, cell, row, table, grid, BUB, ANS, px };
