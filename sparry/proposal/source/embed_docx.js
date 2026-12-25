// node embed_docx.js file.docx : store Be Vietnam Pro (regular + bold, one family) inside the document
const Z = require('jszip'), fs = require('fs'), crypto = require('crypto'); const F = process.argv[2];
(async () => {
  const z = await Z.loadAsync(fs.readFileSync(F)); const guid = () => '{' + crypto.randomUUID().toUpperCase() + '}';
  const obf = (buf, g) => { const k = Buffer.from(g.replace(/[{}-]/g, ''), 'hex').reverse(), b = Buffer.from(buf); for (let i = 0; i < 32; i++) b[i] ^= k[i % 16]; return b };
  const reg = fs.readFileSync(__dirname + '/fonts/BeVietnamPro-Regular.ttf'), bold = fs.readFileSync(__dirname + '/fonts/BeVietnamPro-Bold.ttf'), g1 = guid(), g2 = guid();
  const os2 = b => { const n = b.readUInt16BE(4); for (let i = 0; i < n; i++) { const o = 12 + i * 16; if (b.toString('latin1', o, o + 4) === 'OS/2') return b.readUInt32BE(o + 8) } }; const o = os2(reg), h = n => n.toString(16).toUpperCase().padStart(8, '0');
  const pan = reg.subarray(o + 32, o + 42).toString('hex').toUpperCase(), u = [42, 46, 50, 54].map(q => h(reg.readUInt32BE(o + q))), c = [78, 82].map(q => h(reg.readUInt32BE(o + q)));
  z.file('word/fonts/font1.odttf', obf(reg, g1)); z.file('word/fonts/font2.odttf', obf(bold, g2));
  let ft = await z.file('word/fontTable.xml').async('string');
  const entry = `<w:font w:name="Be Vietnam Pro"><w:panose1 w:val="${pan}"/><w:charset w:val="00"/><w:family w:val="auto"/><w:pitch w:val="variable"/><w:sig w:usb0="${u[0]}" w:usb1="${u[1]}" w:usb2="${u[2]}" w:usb3="${u[3]}" w:csb0="${c[0]}" w:csb1="${c[1]}"/><w:embedRegular r:id="rIdF1" w:fontKey="${g1}"/><w:embedBold r:id="rIdF2" w:fontKey="${g2}"/></w:font>`;
  ft = /<w:fonts[^>]*\/>\s*$/.test(ft) ? ft.replace(/\/>\s*$/, '>' + entry + '</w:fonts>') : ft.replace(/<w:font [\s\S]*(?=<\/w:fonts>)/, '').replace('</w:fonts>', entry + '</w:fonts>'); z.file('word/fontTable.xml', ft);
  z.file('word/_rels/fontTable.xml.rels', `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${[1, 2].map(i => `<Relationship Id="rIdF${i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font${i}.odttf"/>`).join('')}</Relationships>`);
  let st = await z.file('word/settings.xml').async('string'); st = st.replace('<w:displayBackgroundShape/>', '<w:displayBackgroundShape/><w:embedTrueTypeFonts/>').replace('<w:defaultTabStop', '<w:hideSpellingErrors/><w:hideGrammaticalErrors/><w:defaultTabStop').replace('</w:compat>', '</w:compat><w:doNotAutoCompressPictures/>'); z.file('word/settings.xml', st);
  let ct = await z.file('[Content_Types].xml').async('string'); if (!/Extension="odttf"/.test(ct)) ct = ct.replace('<Override', '<Default ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont" Extension="odttf"/><Override'); z.file('[Content_Types].xml', ct);
  const out = new Z(); for (const n of ['[Content_Types].xml', ...Object.keys(z.files).filter(n => n !== '[Content_Types].xml')]) if (!z.files[n].dir) out.file(n, await z.files[n].async('nodebuffer'), { createFolders: false });
  fs.writeFileSync(F, await out.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE', compressionOptions: { level: 9 } })); console.log('fonts stored in', F.split('/').pop(), (fs.statSync(F).size / 1e6).toFixed(1) + ' MB');
})().catch(e => { console.error(e); process.exit(1) });
