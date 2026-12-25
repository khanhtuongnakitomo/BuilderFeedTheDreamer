# Build the proposal and the slides

These scripts write the Word and PowerPoint files. Use them for bigger changes, because they keep both languages, the page references and the source numbers in step.

## Before you start

- Node.js 20 or newer
- Word and PowerPoint on Windows, only to export the PDFs
- Microsoft Edge, only to redraw the pictures

## Build

```powershell
npm install
```

```powershell
npm run build
```

The files land in `out/`. Check them, then copy them over the ones in the folder above. To build one language, run `node build.js vi` or `node build.js en`.

A correct build has 21 pages for each proposal and 19 slides for each deck.

## Where the text is

Each sentence is written once as `L('Vietnamese', 'English')`.

| File | Holds |
|---|---|
| `doc.js` | Proposal pages 1 to 5: cover, contents, summary, the problem |
| `doc2.js` | Proposal pages 6 to 15: solution, value, difference, AI, architecture, measurement, MVP |
| `doc3.js` | Proposal pages 16 to 21: market, risk, team, sources |
| `deck.js` | Slides 1 to 5 |
| `deck2.js` | Slides 6 to 12 |
| `deck3.js`, `mid.js` | Slides 13 to 19 |
| `refs.js`, `short.js` | The 29 sources, long and short names |
| `lib.js`, `dx.js`, `px.js` | Colours, cards, tables and slide layouts |
| `theme.js`, `embed_docx.js`, `embed_pptx.js` | Put the colours and the font inside the files |
| `art.js`, `art2.js`, `arch.js` | Draw the covers, figures and architecture diagram |

After changing a picture script, run `npm run pictures` and build again.

## Good to know

- Page numbers in the contents and in "see page" links are set by hand in `PG`, at the top of `doc.js`. Update them if a chapter moves.
- In `doc.js`, `{{hn}}` adds a source number. The numbers follow the order of first use, so moving a sentence can change them. If that happens, update `ORDER` in `px.js`, which gives the slides the same numbers.
- `**bold**` works inside any text.
- Be Vietnam Pro has no arrows, check marks or Greek letters. Use words or icons instead.
- `fonts/` holds the two font files, with their open licence. Install them if a program shows another font.
