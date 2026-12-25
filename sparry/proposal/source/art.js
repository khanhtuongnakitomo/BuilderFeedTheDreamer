// Draws covers, chapter panels and figures in the website's style. node art.js [names,comma] [vi|en]
const { chromium } = require('playwright-core');
const K = require('./lib'); const { fs, C, logo, fileUrl, crestStar, crestFeathers, starPts, starry, parry } = K;
const H = c => '#' + c, V = K.V;
const css = `@font-face{font-family:BVP;font-weight:400 500;src:url(${fileUrl(V + '/public/be-vietnam-pro-regular.woff2')})}@font-face{font-family:BVP;font-weight:600 700;src:url(${fileUrl(V + '/public/be-vietnam-pro-bold.woff2')})}
*{box-sizing:border-box;margin:0;padding:0}body{font-family:BVP,'Segoe UI';color:#1f2151;background:transparent;-webkit-font-smoothing:antialiased;letter-spacing:-.018em;font-variant-numeric:tabular-nums}
.art{position:relative;margin:0 0 6mm}.abs{position:absolute}b{font-weight:700}
.mk{background:#ffc93c;color:#1f2151;border-radius:.18em;padding:.02em .14em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
svg{letter-spacing:0}.pill{display:inline-block;border-radius:99mm;font-weight:700}`;
const star = (x, y, s, fill, rot = 0, extra = '') => `<svg class="abs" style="left:${x}mm;top:${y}mm;width:${s}mm;height:${s}mm;transform:rotate(${rot}deg);${extra}" viewBox="-4 -4 108 108"><polygon points="${starPts}" fill="${fill}" stroke="${fill}" stroke-width="7" stroke-linejoin="round"/></svg>`;
const wave = (x, y, w, h, n, fill, f2, seed = 3) => { let s = ''; for (let i = 0; i < n; i++) { const t = i / (n - 1); const v = Math.max(.1, Math.abs(Math.sin(i * .55 + seed) * .55 + Math.sin(i * 1.7 + seed * 2) * .45) * (.35 + .65 * Math.sin(Math.PI * t))); const bw = w / n * .56; s += `<rect x="${(i * w / n).toFixed(2)}" y="${((h - h * v) / 2).toFixed(2)}" width="${bw.toFixed(2)}" height="${(h * v).toFixed(2)}" rx="${(bw / 2).toFixed(2)}" fill="${i > n * .62 && f2 ? f2 : fill}"/>` } return `<svg class="abs" style="left:${x}mm;top:${y}mm;width:${w}mm;height:${h}mm" viewBox="0 0 ${w} ${h}">${s}</svg>` };
const dots = (cx, cy, r, w, n, cols, arc) => { let s = '', a = 7; const rnd = () => (a = (a * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n; i++) { const t = rnd() * Math.PI * 2, q = r + (rnd() + rnd() - 1) * w, d = .16 + rnd() * .5; const deg = (t * 180 / Math.PI + 360) % 360; const c = arc && deg > 262 && deg < 292 ? cols[1] : (rnd() > .94 ? '#fff' : cols[0]); s += `<circle cx="${(cx + q * Math.cos(t)).toFixed(2)}" cy="${(cy + q * Math.sin(t)).toFixed(2)}" r="${d.toFixed(2)}" fill="${c}"/>` } return s };
const img = (src, x, y, w, extra = '') => `<img class="abs" src="${fileUrl(src)}" style="left:${x}mm;top:${y}mm;width:${w}mm;${extra}">`;
const crest = (svg, cx, cy, s, extra = '') => `<div class="abs" style="left:${cx - s / 2}mm;top:${cy - s / 2}mm;width:${s}mm;height:${s}mm;${extra}">${svg.replace('<svg', '<svg style="width:100%;height:100%;display:block"')}</div>`;

function build(lang) {
  const L = (vi, en) => lang === 'vi' ? vi : en, A = {};
  const add = (n, w, h, html, style = '') => { A[n] = `<div class="art" data-n="${n}" style="width:${w}mm;height:${h}mm;${style}">${html}</div>` };
  // ---------- cover (A4) ----------
  const big = L('Đừng học vẹt.', 'Don’t parrot.');
  add('cover', 210, 297, `
   <div class="abs" style="left:8mm;top:8mm;width:194mm;height:116mm;background:#5457c9;border-radius:24mm 24mm 24mm 4mm;overflow:hidden">
     ${[1, 2, 3].map(i => `<div class="abs" style="left:13mm;top:${29.5 + 24 * i}mm;font-weight:700;font-size:64pt;line-height:24mm;letter-spacing:-.045em;white-space:nowrap;color:rgba(255,255,255,${[.13, .08, .05][i - 1]})">${big}</div>`).join('')}
     <div class="abs" style="left:14mm;top:12mm;width:38mm">${logo('#fff')}</div>
   </div>
   <div class="abs" style="right:15mm;top:88mm;width:${L(150, 88)}mm;height:42mm;background:#ffc93c;border-radius:20mm 20mm 4mm 20mm;box-shadow:0 0 0 3.6mm #fff"></div>
   <div class="abs" style="left:8mm;top:222mm;width:94mm;height:67mm;background:#e6e7f8;border-radius:18mm 18mm 18mm 4mm;overflow:hidden">${crest(crestStar('#d3d4f2', '#c3c4ed'), 47, 34, 116)}</div>
   <div class="abs" style="left:108mm;top:222mm;width:94mm;height:67mm;background:#ffe3da;border-radius:18mm 18mm 4mm 18mm;overflow:hidden">${crest(crestFeathers('#ffdbd0', '#ffd4c7', '#fff0eb', '#ffc8b9', '#ffd583'), 47, 34, 116)}</div>
   ${img(starry(25), 21, 210, 76)}${img(parry(20), 119, 211, 74)}`, 'background:#fff');
  // ---------- chapter panels: 194mm wide, placed at x=8mm y=8mm ----------
  const hero = (n, no, name, bg, fg, h, art, r = '20mm 20mm 20mm 3.6mm') => add(n, 194, h, `<div class="abs" style="inset:0;background:${bg};border-radius:${r};overflow:hidden">${art}
     <div class="abs" style="left:13mm;top:10.5mm;height:8.4mm;min-width:11.6mm;padding:0 2.6mm;text-align:center;background:${bg === '#ffc93c' ? '#1f2151' : '#ffc93c'};color:${bg === '#ffc93c' ? '#fff' : '#1f2151'};border-radius:4mm 4mm 4mm 1mm;font-weight:700;font-size:11.5pt;line-height:8.2mm">${no}</div>
     <div class="abs" style="left:27.4mm;top:10.5mm;color:${fg};font-weight:700;font-size:11pt;line-height:8.2mm">${name}</div>
     <div class="abs" style="right:13mm;top:10.6mm;width:22mm">${logo(fg, bg === '#ffc93c' ? '#fff' : bg === '#ff8a6b' ? '#ffc93c' : '#ffc93c')}</div></div>`);
  const navyCrest = crestStar('#2a2c5f', '#34366f'), indCrest = crestStar('#6063d0', '#6e71d6'), corFeather = crestFeathers('#ff9478', '#ff9a80', '#ff8a6b', '#ffab95', '#ffc93c'), yelCrest = crestStar('#ffd159', '#f7bd2b');
  hero('h_problem', '02', L('Vấn đề', 'The problem'), '#1f2151', '#fff', 104, crest(navyCrest, 162, 40, 128));
  hero('h_solution', '03', L('Giải pháp', 'The solution'), '#5457c9', '#fff', 70, crest(indCrest, 158, 42, 120) + img(starry(27), 134, 17.5, 55));
  hero('h_value', '04', L('Người dùng và giá trị', 'Users and value'), '#ff8a6b', '#1f2151', 70, crest(corFeather, 158, 44, 126) + img(parry(20), 133, 18, 54));
  hero('h_diff', '05', L('Điểm khác biệt', 'What is different'), '#ffc93c', '#1f2151', 70, crest(yelCrest, 160, 40, 122) + `<div class="abs" style="left:139mm;top:25mm;width:40mm;height:27mm;background:#5457c9;border-radius:9mm 9mm 9mm 1.8mm;color:#fff;font-weight:700;font-size:40pt;line-height:25mm;text-align:center">?</div><div class="abs" style="left:158mm;top:45mm;width:22mm;height:15mm;background:#ff8a6b;border-radius:5mm 5mm 1mm 5mm;box-shadow:0 0 0 1.6mm #ffc93c"></div>${star(164.4, 47.8, 9, '#fff')}`);
  hero('h_ai', '06', L('Phương pháp AI', 'AI method'), '#5457c9', '#fff', 70, wave(118, 25, 63, 38, 27, '#7376dc', '#ffc93c', 5));
  hero('h_arch', '07', L('Kiến trúc', 'Architecture'), '#e6e7f8', '#1f2151', 70, (() => { let s = ''; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const x = 124 + i * 19, y = 20 + j * 19 - (i % 2 ? 0 : 0); s += `<div class="abs" style="left:${x}mm;top:${y}mm;width:15mm;height:15mm;border:.5mm solid #b9bbe9;border-radius:4mm"></div>` + (i < 3 ? `<div class="abs" style="left:${x + 15}mm;top:${y + 7.2}mm;width:4mm;height:.5mm;background:#b9bbe9"></div>` : '') + (j < 3 ? `<div class="abs" style="left:${x + 7.2}mm;top:${y + 15}mm;width:.5mm;height:4mm;background:#b9bbe9"></div>` : '') + star(x + 3.9, y + 3.6, 7, (i + j * 3) % 5 === 1 ? '#ff8a6b' : (i * 2 + j) % 3 ? '#ffc93c' : '#5457c9') } return s })());
  hero('h_measure', '08', L('Đo lường', 'Measurement'), '#1f2151', '#fff', 70, `<svg class="abs" style="left:112mm;top:0;width:72mm;height:70mm" viewBox="0 0 72 70">${dots(36, 43, 22.6, 1.9, 820, ['#ffc93c', '#ff8a6b'], true)}</svg><div class="abs" style="left:112mm;top:26.6mm;width:72mm;text-align:center;color:#ffc93c;font-weight:700;font-size:54pt;letter-spacing:-.05em;line-height:22mm">3</div><div class="abs" style="left:112mm;top:46.4mm;width:72mm;text-align:center;color:#fff;font-weight:700;font-size:12pt;line-height:4.9mm">${L('phút', 'minutes')}<br><span style="font-weight:400;font-size:8.4pt;color:#d5d6ea">${L('duyệt mỗi sinh viên', 'to review a student')}</span></div>`);
  hero('h_mvp', '09', L('MVP và lộ trình', 'MVP and roadmap'), '#ff8a6b', '#1f2151', 70, `<svg class="abs" style="left:104mm;top:14mm;width:90mm;height:56mm" viewBox="0 0 90 56"><path d="M6 52C20 52 21 40 34 40S50 42 58 32 64 20 70 19" fill="none" stroke="#ffc93c" stroke-width="1.6" stroke-linecap="round"/>${[[6, 52], [34, 40], [58, 32]].map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="2.6" fill="#1f2151"/>`).join('')}</svg>` + star(165, 22.5, 18, '#ffc93c', 8) + img(parry(10), 142, 41, 34));
  hero('h_market', '10', L('Thị trường', 'Market'), '#ffc93c', '#1f2151', 70, crest(yelCrest, 160, 42, 126) + `<div class="abs" style="left:140mm;top:22mm;width:38mm;height:38mm;background:#1f2151;border-radius:12mm 12mm 12mm 2.4mm"></div>` + star(148.4, 29.8, 21, '#ffc93c', -8));
  hero('h_risk', '11', L('Dữ liệu, pháp lý và rủi ro', 'Data, law and risk'), '#1f2151', '#fff', 70, `<svg class="abs" style="left:108mm;top:14mm;width:86mm;height:56mm" viewBox="0 0 86 56"><path d="M14 38H76" stroke="#4b4d86" stroke-width=".4"/><path d="M2 49C22 49 26 47 34 32S44 14 50 14s10 11 15 23 7 12 11 12" fill="none" stroke="#ffc93c" stroke-width="1.7" stroke-linecap="round"/><circle cx="50" cy="14" r="3.6" fill="#ff8a6b"/></svg>`);
  hero('h_team', '12', L('Đội ngũ và đề nghị', 'Team and request'), '#5457c9', '#fff', 70, crest(indCrest, 154, 44, 122) + img(starry(25), 117, 24, 47) + img(parry(20), 151, 24, 46));
  // ---------- figures ----------
  const F = 'font-size:8.4pt;line-height:4.1mm;color:#5c5e82';
  { // UK chart
    const W = 82, Hh = 76, base = 55, sc = .42, X = [10.5, 34, 57.5], a = [53, 88, 94], b = [3, 8, 12];
    const yr = ['2024', '2025', '2026']; let s = '';
    X.forEach((x, i) => { s += `<path d="${K.rr(x, base - a[i] * sc, 9, a[i] * sc, [1.4, 1.4, 0, 0])}" fill="#5457c9"/><path d="${K.rr(x + 9.6, base - b[i] * sc, 6, b[i] * sc, [1.1, 1.1, 0, 0])}" fill="#ff8a6b"/><text x="${x + 4.5}" y="${base - a[i] * sc - 1.8}" text-anchor="middle" font-size="4.9" font-weight="700" fill="#1f2151" letter-spacing="-.1">${a[i]}%</text><text x="${x + 12.9}" y="${base - b[i] * sc - 1.4}" text-anchor="middle" font-size="3.3" font-weight="700" fill="#1f2151">${b[i]}%</text><text x="${x + 7.6}" y="${base + 5}" text-anchor="middle" font-size="3.3" fill="#5c5e82">${yr[i]}</text>` });
    add('chart_uk', W, Hh, `<svg viewBox="0 0 ${W} ${Hh}" style="width:100%;height:100%;font-family:BVP"><path d="${K.rr(0, 0, W, Hh, [9, 9, 9, 1.8])}" fill="#f3f4fb"/><path d="M8 ${base}H${W - 8}" stroke="#c9cade" stroke-width=".25"/>${s}<rect x="10.5" y="64.2" width="2.6" height="2.6" rx=".7" fill="#5457c9"/><text x="14.6" y="66.6" font-size="2.95" fill="#1f2151">${L('Dùng AI cho bài chấm điểm', 'Used AI for assessed work')}</text><rect x="10.5" y="69" width="2.6" height="2.6" rx=".7" fill="#ff8a6b"/><text x="14.6" y="71.4" font-size="2.95" fill="#1f2151">${L('Đưa thẳng văn bản AI vào bài', 'Pasted AI text in directly')}</text></svg>`);
  }
  { // eight steps
    const st = L([['Tải bài giảng', 'Giảng viên', 1], ['AI soạn câu hỏi', 'Có trang nguồn', 0], ['Duyệt, khóa đề', 'Giảng viên', 1], ['Phân câu hỏi', 'Mỗi em một bộ', 0], ['Thi vấn đáp', 'Hỏi, hỏi tiếp, xác minh', 0], ['Chấm đề xuất', 'Trích dẫn, độ tin cậy', 0], ['Chốt điểm', 'Giảng viên', 1], ['Trả kết quả', 'Phiếu, sổ điểm, nhận xét', 0]],
      [['Upload a lecture', 'Lecturer', 1], ['AI drafts questions', 'With source pages', 0], ['Approve and lock', 'Lecturer', 1], ['Assign questions', 'One set per student', 0], ['Oral exam', 'Ask, follow up, verify', 0], ['Propose a grade', 'Quotes, confidence', 0], ['Set the grade', 'Lecturer', 1], ['Return results', 'Slip, gradebook, notes', 0]]);
    const w = 39.2, g = 4.4, h = 17.5; let s = '';
    st.forEach((t, i) => { const r = i > 3 ? 1 : 0, c = r ? i - 4 : i, x = c * (w + g), y = r * (h + 5.4); s += `<div class="abs" style="left:${x}mm;top:${y}mm;width:${w}mm;height:${h}mm;background:${t[2] ? '#ffc93c' : '#e6e7f8'};border-radius:5mm 5mm 5mm 1.2mm;padding:3.1mm 3.4mm"><div style="font-weight:700;font-size:9.6pt;line-height:4.6mm;white-space:nowrap"><span style="opacity:.55">${i + 1}&nbsp;</span>${t[0]}</div><div style="font-size:8.2pt;line-height:4.2mm;margin-top:1.1mm;color:${t[2] ? '#1f2151' : '#5c5e82'};white-space:nowrap">${t[1]}</div></div>`; if (c < 3) s += `<svg class="abs" style="left:${x + w + .7}mm;top:${y + h / 2 - 1.5}mm;width:3mm;height:3mm" viewBox="0 0 10 10"><path d="M2 1l5 4-5 4" fill="none" stroke="#8587a6" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>` });
    add('steps8', 170, 40.4, s);
  }
  { // trace chain
    const t = L([['Lời nói', '“…không có sinh viên nào để đếm.”', '#ffe3da'], ['Thời điểm', '00:31 trong bản ghi', '#e6e7f8'], ['Bài giảng', 'Trang 12, DB101', '#e6e7f8'], ['AI đề xuất', '6,9 trên 10', '#fff1cc'], ['Giảng viên chốt', '7,5 trên 10', '#ffc93c']],
      [['The words', '“…no student to count.”', '#ffe3da'], ['The moment', '00:31 in the recording', '#e6e7f8'], ['The lecture', 'Page 12, DB101', '#e6e7f8'], ['AI proposes', '6.9 out of 10', '#fff1cc'], ['Lecturer decides', '7.5 out of 10', '#ffc93c']]);
    const w = L([42.4, 30, 27, 30.4, 32.2], [38.4, 30, 26, 33.4, 34.2]), g = 2; let x = 0, s = '';
    t.forEach((q, i) => { s += `<div class="abs" style="left:${x}mm;top:2mm;width:${w[i]}mm;height:22mm;background:${q[2]};border-radius:5.4mm 5.4mm ${i === 4 ? '5.4mm 5.4mm' : '5.4mm 1.3mm'};padding:3.6mm 3.6mm;box-shadow:0 0 0 .9mm #fff"><div style="font-size:8.2pt;line-height:4mm;color:${i === 4 ? '#1f2151' : '#5c5e82'}">${q[0]}</div><div style="font-weight:700;font-size:${i > 2 ? 11.5 : 9.2}pt;line-height:${i > 2 ? 5.4 : 4.6}mm;margin-top:1.2mm;letter-spacing:-.025em">${q[1]}</div></div>`; x += w[i] + g });
    add('trace', 170, 26, s);
  }
  { // simulation bars
    const W = 82, Hh = 70, base = 47, sc = .62; let s = '';
    [[12, 39, 48, L('Chỉ camera', 'Camera alone')], [46, 33, 10, L('Thêm một câu hỏi', 'One more question')]].forEach(([x, a, b, n], i) => { s += `<path d="${K.rr(x, base - a * sc, 11.5, a * sc, [1.5, 1.5, 0, 0])}" fill="#5457c9"/><path d="${K.rr(x + 12.1, base - b * sc, 11.5, b * sc, [1.5, 1.5, 0, 0])}" fill="#ff8a6b"/><text x="${x + 5.75}" y="${base - a * sc - 1.7}" text-anchor="middle" font-size="5" font-weight="700" fill="#1f2151">${a}</text><text x="${x + 17.85}" y="${base - b * sc - 1.7}" text-anchor="middle" font-size="5" font-weight="700" fill="#1f2151">${b}</text><text x="${x + 11.8}" y="${base + 5}" text-anchor="middle" font-size="3.3" font-weight="700" fill="#1f2151">${n}</text>` });
    add('sim', W, Hh, `<svg viewBox="0 0 ${W} ${Hh}" style="width:100%;height:100%;font-family:BVP"><path d="${K.rr(0, 0, W, Hh, [9, 9, 9, 1.8])}" fill="#f3f4fb"/><path d="M7 ${base}H${W - 7}" stroke="#c9cade" stroke-width=".25"/>${s}<rect x="12" y="57.4" width="2.6" height="2.6" rx=".7" fill="#5457c9"/><text x="16.2" y="59.8" font-size="2.95" fill="#1f2151">${L('Gian lận bị phát hiện', 'Real cases found')}</text><rect x="12" y="62.2" width="2.6" height="2.6" rx=".7" fill="#ff8a6b"/><text x="16.2" y="64.6" font-size="2.95" fill="#1f2151">${L('Người trung thực bị nghi', 'Honest students flagged')}</text></svg>`);
  }
  { // hours
    const W = 170, Hh = 40; add('hours', W, Hh, `<svg viewBox="0 0 ${W} ${Hh}" style="width:100%;height:100%;font-family:BVP"><path d="${K.rr(0, 0, W, Hh, [9, 9, 9, 1.8])}" fill="#f3f4fb"/>
      <text x="8" y="14.6" font-size="3.4" fill="#1f2151">${L('Vấn đáp truyền thống', 'Traditional oral exam')}</text><path d="${K.rr(47, 8, 92, 10, [0, 2, 2, 0])}" fill="#c3c4ed"/><text x="142" y="15.2" font-size="6" font-weight="700" fill="#1f2151" letter-spacing="-.15">${L('25 giờ', '25 h')}</text>
      <text x="8" y="28.9" font-size="3.4" fill="#1f2151">${L('Với Sparry (mục tiêu)', 'With Sparry (target)')}</text><path d="${K.rr(47, 22, 18.4, 10, [0, 2, 2, 0])}" fill="#5457c9"/><text x="68.4" y="29.2" font-size="6" font-weight="700" fill="#1f2151" letter-spacing="-.15">${L('5 giờ', '5 h')}</text></svg>`);
  }
  { // latency
    const seg = L([['Nhận biết dứt lời', 400], ['Nhận dạng giọng nói', 300], ['Chọn và sinh câu tiếp', 900], ['Kiểm tra bằng mã', 100], ['Âm thanh đầu tiên', 500], ['Đường truyền', 300]], [['End of speech', 400], ['Speech to text', 300], ['Pick and write the next question', 900], ['Code check', 100], ['First audio', 500], ['Network', 300]]);
    const col = ['#c3c4ed', '#8f91dd', '#5457c9', '#1f2151', '#ff8a6b', '#ffc93c'], k = 170 / 2500; let x = 0, s = '';
    const nf = v => L(v / 1000 + '', v / 1000 + '').replace('.', L(',', '.'));
    seg.forEach((g, i) => { const w = g[1] * k, tight = g[1] < 150; s += `<div class="abs" style="left:${x + (i ? .3 : 0)}mm;top:0;width:${w - (i ? .3 : 0)}mm;height:9.5mm;background:${col[i]};${i === 0 ? 'border-radius:3mm 0 0 1mm' : i === 5 ? 'border-radius:0 3mm 3mm 0' : ''};color:${i === 2 || i === 3 ? '#fff' : '#1f2151'};font-weight:700;font-size:9pt;line-height:9.3mm;text-align:center">${tight ? '' : nf(g[1])}</div><div class="abs" style="left:${x - (tight ? 6 : 0)}mm;top:${tight ? 17.6 : 11}mm;width:${Math.max(w, tight ? 19 : 0)}mm;text-align:center;font-size:7.9pt;line-height:3.5mm;color:#1f2151">${g[0]}${tight ? ' <b>' + nf(g[1]) + '</b>' : ''}</div>`; if (tight) s += `<div class="abs" style="left:${x + w / 2 - .1}mm;top:9.6mm;width:.25mm;height:8mm;background:#8587a6"></div>`; x += w });
    add('latency', 170, 25, s);
  }
  { // market squares, areas to scale: 514 / 266.6 / 8
    const a = 74, b = a * Math.sqrt(266.6 / 514), c = a * Math.sqrt(8 / 514);
    add('market', a, a, `<div class="abs" style="inset:0;background:#e6e7f8;border-radius:12mm 12mm 12mm 2.4mm"></div><div class="abs" style="left:0;bottom:0;width:${b}mm;height:${b}mm;background:#5457c9;border-radius:10mm 10mm 10mm 2.4mm"></div><div class="abs" style="left:0;bottom:0;width:${c}mm;height:${c}mm;background:#ffc93c;border-radius:2.6mm 2.6mm 2.6mm 2.4mm"></div>
      <div class="abs" style="left:7mm;top:5.6mm;font-weight:700;font-size:15pt;line-height:6mm;letter-spacing:-.03em">TAM<span style="font-weight:400;font-size:9pt;letter-spacing:0"> &nbsp;${L('514 tỷ ₫/năm', '514 bn ₫/yr')}</span></div>
      <div class="abs" style="left:7mm;top:${a - b + 6}mm;color:#fff;font-weight:700;font-size:15pt;line-height:6mm;letter-spacing:-.03em">SAM<span style="font-weight:400;font-size:9pt;letter-spacing:0"> &nbsp;${L('266,6 tỷ ₫', '266.6 bn ₫')}</span></div>
      <div class="abs" style="left:${c + 2.6}mm;bottom:2.2mm;color:#fff;font-weight:700;font-size:13pt;line-height:5.4mm;letter-spacing:-.03em">SOM<span style="font-weight:400;font-size:9pt;letter-spacing:0"> &nbsp;${L('8 tỷ ₫', '8 bn ₫')}</span></div>`);
  }
  { // roadmap
    const t = L([['02/01/2027', 'MVP Vòng 2', 'Studio, Room, Shield, Desk chạy với một bài giảng thật', 'Người ngoài nhóm tự thi trọn một buổi'], ['Tháng 1–3', 'Thử với giảng viên', 'Gym đầy đủ, hướng nhìn, 3–5 giảng viên', 'QWK ≥ 0,70 và ≤ 3 phút mỗi sinh viên'], ['Quý 2–3', 'Một khoa', 'Insight, kết nối LMS, hồ sơ AI rủi ro cao', 'Một khoa dùng có trả phí'], ['Từ quý 4', 'Nhiều trường', 'Bán cùng đơn vị VNPT địa phương', '22.000 sinh viên trả phí']],
      [['2 Jan 2027', 'Round 2 MVP', 'Studio, Room, Shield and Desk work on one real lecture', 'An outsider finishes a full exam alone'], ['Jan–Mar', 'Lecturer trials', 'Full Gym, gaze signal, 3–5 lecturers', 'QWK ≥ 0.70 and ≤ 3 minutes per student'], ['Q2–Q3', 'One department', 'Insight, LMS link, high-risk AI file', 'One paying department'], ['From Q4', 'More universities', 'Sold with local VNPT units', '22,000 paying students']]);
    const bg = ['#ffc93c', '#e6e7f8', '#ffe3da', '#5457c9'], w = 39.8, g = 3.6; let s = `<div class="abs" style="left:4mm;top:3.6mm;width:162mm;height:.9mm;background:#ffc93c;border-radius:1mm"></div>`;
    t.forEach((q, i) => { const x = i * (w + g), wh = i === 3; s += (i === 0 ? star(x + 2.6, -.6, 9, '#ffc93c') : `<div class="abs" style="left:${x + 4.2}mm;top:1.2mm;width:5.6mm;height:5.6mm;border-radius:9mm;background:#fff;border:1.5mm solid ${i === 3 ? '#5457c9' : '#1f2151'}"></div>`) + `<div class="abs" style="left:${x}mm;top:11mm;width:${w}mm;height:53mm;background:${bg[i]};color:${wh ? '#fff' : '#1f2151'};border-radius:7mm 7mm ${i === 3 ? '1.6mm 7mm' : '7mm 1.6mm'};padding:4.6mm 4.4mm"><div style="font-size:8.6pt;line-height:4.2mm;opacity:.8">${q[0]}</div><div style="font-weight:700;font-size:12pt;line-height:5.4mm;margin-top:.8mm;letter-spacing:-.03em">${q[1]}</div><div style="font-size:8.6pt;line-height:4.25mm;margin-top:2.2mm">${q[2]}</div><div class="abs" style="left:4.4mm;right:4mm;bottom:4.2mm;font-size:8.6pt;line-height:4.15mm"><span style="opacity:.75">${L('Xong khi', 'Done when')}</span><br><b>${q[3]}</b></div></div>` });
    add('roadmap', 170, 64.5, s);
  }
  require('./arch')(add, L, star, lang);
  return A;
}
(async () => {
  const only = process.argv[2] && process.argv[2] !== 'all' ? process.argv[2].split(',') : null, langs = process.argv[3] ? [process.argv[3]] : ['vi', 'en'];
  const b = await chromium.launch({ channel: 'msedge' });
  await Promise.all(langs.map(async lang => {
    const A = build(lang), names = Object.keys(A).filter(n => !only || only.includes(n)); fs.mkdirSync(`${K.R}/art/${lang}`, { recursive: true });
    const f = `${K.R}/art/${lang}.html`; fs.writeFileSync(f, `<!doctype html><meta charset="utf-8"><style>${css}</style><body>${names.map(n => A[n]).join('\n')}`);
    await Promise.all([0, 1, 2].map(async k => { const c = await b.newContext({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 2.84 }); const g = await c.newPage(); await g.goto(fileUrl(f)); await g.evaluate(() => document.fonts.ready); for (const n of names.filter((_, i) => i % 3 === k)) await g.locator(`[data-n="${n}"]`).screenshot({ path: `${K.R}/art/${lang}/${n}.png`, omitBackground: true }); await c.close() }));
    console.log(lang, names.length);
  })); await b.close();
})();
