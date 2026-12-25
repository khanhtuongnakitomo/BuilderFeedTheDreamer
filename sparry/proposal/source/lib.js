// Shared brand kit for the Sparry proposal and deck (values from sparry.vercel.app)
const fs = require('fs'), path = require('path');
const R = __dirname, V = __dirname + '/brand';
const C = { indigo: '5457C9', coral: 'FF8A6B', yellow: 'FFC93C', navy: '1F2151', mist: 'F3F4FB', ink2: '5C5E82', soft: '8587A6',
  t1: 'E6E7F8', t2: 'FFE3DA', t3: 'FFF1CC', line: 'DDDEE8', white: 'FFFFFF', p2: '2B2D61', p3: '353771', mut: 'BFC0D6', mut2: 'D5D6EA' };
const logoJ = JSON.parse(fs.readFileSync(V + '/src/logo.json', 'utf8'));
const xs = logoJ.star.map(q => q[0]), ys = logoJ.star.map(q => q[1]);
const uri = f => 'data:image/' + (f.endsWith('.svg') ? 'svg+xml' : 'png') + ';base64,' + fs.readFileSync(f).toString('base64');
const fileUrl = f => 'file:///' + f.replace(/\\/g, '/');
const logo = (color = '#1f2151', star = '#ffc93c', attrs = '') => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="240 227 143 48" ${attrs}>` +
  logoJ.strokes.map(d => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${logoJ.width}" stroke-linecap="round" stroke-linejoin="round"/>`).join('') +
  `<polygon points="${logoJ.star.map(q => q.join(',')).join(' ')}" fill="${star}" stroke="${star}" stroke-width="1.9" stroke-linejoin="round"/></svg>`;
// rounded rectangle with four radii: tl tr br bl
const rr = (x, y, w, h, r) => { const [a, b, c, d] = Array.isArray(r) ? r : [r, r, r, r]; return `M${x + a} ${y}H${x + w - b}A${b} ${b} 0 0 1 ${x + w} ${y + b}V${y + h - c}A${c} ${c} 0 0 1 ${x + w - c} ${y + h}H${x + d}A${d} ${d} 0 0 1 ${x} ${y + h - d}V${y + a}A${a} ${a} 0 0 1 ${x + a} ${y}Z`; };
// crest patterns lifted from the site, recoloured per surface
const crestStar = (shape, line) => fs.readFileSync(R + '/assets/crest_star.svg', 'utf8').replace(/color\(srgb 0\.8275[^)]*\)/g, shape).replace(/color\(srgb 0\.7645[^)]*\)/g, line);
const crestFeathers = (a, b, edge, quill, hot) => fs.readFileSync(R + '/assets/crest_feathers.svg', 'utf8').replace(/color\(srgb 1 0\.858784[^)]*\)/g, a).replace(/color\(srgb 1 0\.830863[^)]*\)/g, b).replace(/color\(srgb 1 0\.939608[^)]*\)/g, edge).replace(/color\(srgb 1 0\.78549[^)]*\)/g, quill).replace(/color\(srgb 1 0\.834118[^)]*\)/g, hot);
const starPts = '50,0 63,33 98,36 71,58 80,93 50,74 20,93 29,58 2,36 37,33';
const starry = n => `${V}/public/starry/${String(n).padStart(2, '0')}.png`, parry = n => `${V}/public/parry/${String(n).padStart(2, '0')}.png`;
const mm = v => v / 25.4 * 96;           // mm -> CSS px
const EMU = v => Math.round(v * 36000);  // mm -> EMU
const DXA = v => Math.round(v * 56.6929); // mm -> twentieths of a point
module.exports = { fs, path, R, V, C, logo, uri, fileUrl, rr, crestStar, crestFeathers, starPts, starry, parry, mm, EMU, DXA };
