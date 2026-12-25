// Writes the Sparry colours into the theme of a .pptx. pptxgenjs always saves Office's own palette,
// so without this step every theme colour in the slides would turn blue or orange.
const fs = require('fs'), JSZip = require('jszip');
const SLOTS = ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'];
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

async function applyTheme(file, { name, colors }) {
  for (const k of SLOTS) if (!/^[0-9A-F]{6}$/i.test(colors[k] || '')) throw new Error(`Theme colour ${k} must be six hex digits`);
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const scheme = `<a:clrScheme name="${esc(name)}">` + SLOTS.map(k => `<a:${k}><a:srgbClr val="${colors[k].toUpperCase()}"/></a:${k}>`).join('') + '</a:clrScheme>';
  for (const part of Object.keys(zip.files)) {
    if (/^ppt\/theme\/theme\d+\.xml$/.test(part)) {
      const xml = await zip.file(part).async('string');
      if (!/<a:clrScheme[\s\S]*?<\/a:clrScheme>/.test(xml)) throw new Error(`${part} has no colour scheme`);
      zip.file(part, xml.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, () => scheme).replace(/(<a:(?:theme|fontScheme)\b[^>]*\bname=")[^"]*/g, (m, a) => a + esc(name)), { createFolders: false });
    } else if (/^ppt\/charts\/chart\d+\.xml$/.test(part)) {
      // PowerPoint repairs files with this value, so use the one it expects
      const xml = await zip.file(part).async('string');
      zip.file(part, xml.replace(/<c:crossesAt val="autoZero"\/>/g, '<c:crosses val="autoZero"/>'), { createFolders: false });
    }
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }));
}
module.exports = { applyTheme };
