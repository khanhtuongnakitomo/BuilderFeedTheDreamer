// Architecture figure, 170mm wide
module.exports = (add, L, star) => {
  const chip = (t, sub, bg, fg, w) => `<div style="background:${bg};color:${fg};border-radius:2.6mm;padding:1.35mm 2.2mm;${w ? 'width:' + w + 'mm;' : 'flex:1 1 0;'}font-size:8.1pt;line-height:3.55mm"><b>${t}</b>${sub ? `<br><span style="font-size:7.3pt;opacity:.86">${sub}</span>` : ''}</div>`;
  const grp = (x, y, w, h, bg, fg, title, body, dir = 'row', r = '6mm 6mm 6mm 1.4mm') => `<div class="abs" style="left:${x}mm;top:${y}mm;width:${w}mm;height:${h}mm;background:${bg};color:${fg};border-radius:${r};padding:2.6mm 3mm"><div style="font-weight:700;font-size:9pt;line-height:4mm;margin-bottom:1.5mm">${title}</div><div style="display:flex;flex-direction:${dir};gap:1.4mm">${body}</div></div>`;
  const arrow = (x, y, v = 1) => `<svg class="abs" style="left:${x}mm;top:${y}mm;width:4mm;height:4.2mm" viewBox="0 0 20 21">${v === 2 ? '' : ''}<path d="M10 1v18M4 13l6 6 6-6" fill="none" stroke="#8587a6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const harr = (x, y) => `<svg class="abs" style="left:${x}mm;top:${y}mm;width:5mm;height:4mm" viewBox="0 0 25 20"><path d="M2 10h21M8 4l-6 6 6 6M17 4l6 6-6 6" fill="none" stroke="#8587a6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const W = '#ffffff', N = '#1f2151';
  let s = '';
  s += grp(0, 0, 170, 20.5, '#f3f4fb', N, L('Thiết bị của người dùng, chạy trên trình duyệt', 'User devices, in the browser'),
    chip(L('Giảng viên', 'Lecturer'), 'Studio, Desk, Insight', W, N) + chip(L('Sinh viên', 'Student'), 'Room, Gym', W, N) + chip(L('Phân tích hình tại máy', 'On-device vision'), L('Video thô không rời máy', 'Raw video never leaves'), W, N) + chip(L('Bộ đệm khi mất mạng', 'Offline buffer'), L('Giữ câu trả lời, gửi lại sau', 'Keeps answers, sends later'), W, N));
  s += arrow(83, 21.2);
  s += `<div class="abs" style="left:0;top:26mm;width:170mm;height:9.6mm;background:#e6e7f8;border-radius:4.8mm;padding:0 5mm;line-height:9.4mm;font-size:8.3pt;white-space:nowrap"><b>${L('Cổng vào', 'Gateway')}</b> &nbsp; ${L('Đăng nhập trường, phân quyền theo lớp &nbsp;·&nbsp; kênh âm thanh hai chiều &nbsp;·&nbsp; kết nối LMS: CSV trước, LTI 1.3 sau', 'University sign-in, access by class &nbsp;·&nbsp; two-way audio channel &nbsp;·&nbsp; LMS link: CSV first, LTI 1.3 later')}</div>`;
  s += arrow(26, 36.4) + arrow(83, 36.4) ;
  s += grp(0, 41.4, 56, 47, '#e6e7f8', N, L('Dịch vụ lõi: mã kiểm soát', 'Core services: code controls'),
    [[L('Thư viện câu hỏi', 'Question library')], [L('Phân câu ngẫu nhiên, chạy lại được', 'Random, repeatable assignment')], [L('Phiên thi: máy trạng thái, tính giờ', 'Exam session: states and clock')], [L('Liêm chính: dấu hiệu mở câu hỏi', 'Integrity: signals open a question')], [L('Duyệt, phúc khảo, sổ điểm', 'Review, appeals, gradebook')]].map(q => `<div style="background:#fff;border-radius:2.4mm;padding:1.25mm 2.4mm;font-size:7.9pt;line-height:3.7mm;white-space:nowrap">${q[0]}</div>`).join(''), 'column');
  s += harr(57, 63);
  s += grp(63, 41.4, 56, 47, '#5457c9', W, L('Điều phối AI: AI đề xuất', 'AI layer: AI proposes'),
    [L('<b>Giáo trình</b>: tách khái niệm', '<b>Curriculum</b>: extracts concepts'), L('<b>Soạn và phản biện</b>: lọc câu kém', '<b>Author and critic</b>: drop weak items'), L('<b>Giám khảo</b>: hỏi, hỏi tiếp', '<b>Examiner</b>: asks and follows up'), L('<b>Hai bộ chấm</b> độc lập', '<b>Two graders</b>, independent'), L('<b>Chốt chặn bằng mã</b>', '<b>Code checks</b>')].map((q, i) => `<div style="background:${i === 4 ? '#ffc93c' : 'rgba(255,255,255,.16)'};color:${i === 4 ? N : '#fff'};border-radius:2.4mm;padding:1.25mm 2.4mm;font-size:7.9pt;line-height:3.7mm;white-space:nowrap">${q}</div>`).join(''), 'column');
  s += harr(120, 63);
  s += grp(126, 41.4, 44, 47, '#ffc93c', N, 'VNPT AI',
    [L('<b>SmartReader</b>: đọc PDF', '<b>SmartReader</b>: reads PDFs'), L('<b>SmartVoice</b>: nghe và nói', '<b>SmartVoice</b>: listen, speak'), L('<b>SmartBot</b>: hỏi đáp Gym', '<b>SmartBot</b>: Gym answers'), L('<b>vnFace</b>: khớp khuôn mặt', '<b>vnFace</b>: matches faces'), L('<b>SmartVision</b>: đếm người', '<b>SmartVision</b>: head count')].map(q => `<div style="background:#fff;border-radius:2.4mm;padding:1.25mm 2.2mm;font-size:7.9pt;line-height:3.7mm;white-space:nowrap">${q}</div>`).join(''), 'column');
  s += arrow(26, 89.2) + arrow(89, 89.2);
  s += grp(0, 94.2, 170, 20, N, W, L('Dữ liệu lưu tại Việt Nam, trên VNPT Cloud', 'Data stays in Vietnam, on VNPT Cloud'),
    chip('PostgreSQL + pgvector', L('Môn học, câu hỏi, điểm', 'Courses, questions, grades'), '#353771', W) + chip('Redis', L('Trạng thái phiên thi', 'Live exam state'), '#353771', W) + chip(L('Kho mã hóa', 'Encrypted store'), L('PDF, âm thanh, biên bản', 'PDFs, audio, transcripts'), '#353771', W) + chip(L('Nhật ký chỉ ghi thêm', 'Append-only log'), L('Mọi điểm và lần sửa', 'Every grade and change'), '#353771', W), 'row', '6mm 6mm 6mm 1.4mm');
  add('arch', 170, 114.4, s);
};
