# Sparry prototype

An AI that questions students out loud about their own Java code, in Vietnamese.
AssemblyAI is the ears and mouth. OpenAI judges the answers. No VNPT services are used.

## Run

Needs Python 3.12 with [uv](https://docs.astral.sh/uv/), and Node 20 or newer.
Keys go in `.env` here or one folder up: `OPENAI_KEY` and `ASSEMBLY_KEY` (see `.env.example`).

```powershell
cd web; npm install; npm run build; cd ..
uv run uvicorn server.main:app --port 8000
```

Open http://localhost:8000 in Chrome or Edge, with a headset. Students start on the first page; lecturers use **Giảng viên**.
Build the web app before starting the server, otherwise the pages are not served.

To try the screens with no keys and no cost, set `SPARRY_MOCK=1` first. There is no voice in that mode.

## How it stays fast

1. The browser sends the microphone in 50 ms pieces, all the time, including while Sparry speaks.
2. When the student pauses, the Judge starts on the words so far. If they carry on, that work is thrown away.
3. When the turn ends, Sparry answers at once from a recorded clip while the Judge finishes.
4. Fixed rules, not an AI, choose the next step. All facts Sparry teaches come from `server/content.py`; the AI only adds one sentence pointing at the student's code.
5. If the student speaks over Sparry, the browser turns the volume down by itself, then the server cancels the rest.

## Where things are

| File | Job |
|---|---|
| `server/interview.py` | Runs the conversation: turns, interruptions, sureness, report |
| `server/turns.py` | Decides when the student has finished speaking |
| `server/rules.py` | Next step, levels, suggested points |
| `server/brain.py` | OpenAI: Judge, second check, code matching, code pointer |
| `server/voice.py` | AssemblyAI: speech to text and text to speech |
| `server/content.py` | The seven Java topics. **Written by AI; a lecturer must approve them** |
| `web/src/audio.ts`, `web/public/capture.js` | Microphone and playback |

## Check

```powershell
uv run pytest
uv run python scripts/live_check.py 8000 learning
uv run python scripts/bench_brain.py
```

The last two use real keys and cost a little. `live_check.py` needs the server running.

## Limits

- No login. Anyone who can open the site can open the lecturer page. Run it on your own machine only.
- Restarting the server ends interviews in progress. Finished ones are kept in `data/sparry.db`.
- Leaving the screen is detected by the browser, so a second device is not noticed.
- Student speech goes to AssemblyAI and OpenAI, outside Vietnam.
