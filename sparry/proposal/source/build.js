// node build.js [vi] [en] : builds the proposal and the slides into out/, then exports the PDFs.
// Without a language it builds both. The PDFs need Word and PowerPoint on Windows.
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
process.chdir(__dirname);
fs.mkdirSync('out', { recursive: true });

const asked = process.argv.slice(2).filter(a => a === 'vi' || a === 'en');
const langs = asked.length ? asked : ['vi', 'en'];
const proposal = l => `Sparry_Proposal_${l.toUpperCase()}`, slides = l => `Sparry_Slides_${l.toUpperCase()}`;
const run = (cmd, args) => new Promise((done, fail) => spawn(cmd, args, { stdio: 'inherit' })
  .on('error', fail).on('exit', code => code ? fail(new Error(`${args.join(' ')} stopped with code ${code}`)) : done()));
const node = (...args) => run(process.execPath, args);
const powershell = (script, file) => run('powershell', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', script, '-File', file]);

(async () => {
  await Promise.all(langs.flatMap(l => [
    node('doc.js', 'out', l).then(() => node('embed_docx.js', `out/${proposal(l)}.docx`)),
    node('deck.js', l),
  ]));
  if (process.platform !== 'win32') return console.log('Done. The PDFs need Word and PowerPoint on Windows, so export them by hand.');
  await Promise.all([
    ...langs.map(l => powershell('word_to_pdf.ps1', path.resolve('out', `${proposal(l)}.docx`))),
    powershell('slides_to_pdf.ps1', langs.map(l => path.resolve('out', `${slides(l)}.pptx`)).join('|')),
  ]);
  console.log('Done. Expected: 21 pages for each proposal and 19 slides for each deck.');
})().catch(e => { console.error(e.message); process.exit(1); });
