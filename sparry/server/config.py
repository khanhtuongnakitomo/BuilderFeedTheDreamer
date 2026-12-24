"""Settings. Keys are read from sparry/.env, then ../.env, then the process environment."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SPARRY_DATA", ROOT / "data"))


def _env() -> dict[str, str]:
    found: dict[str, str] = {}
    for path in (ROOT.parent / ".env", ROOT / ".env"):
        if path.exists():
            for line in path.read_text("utf-8-sig").splitlines():
                key, sep, value = line.strip().partition("=")
                if sep and value.strip() and not key.startswith("#"):
                    found[key.strip()] = value.strip().strip("\"'")
    return {**found, **{k: v for k, v in os.environ.items() if v}}


_E = _env()
MOCK = _E.get("SPARRY_MOCK") == "1"
OPENAI_KEY = _E.get("OPENAI_KEY") or _E.get("OPENAI_API_KEY", "")
ASSEMBLY_KEY = _E.get("ASSEMBLY_KEY") or _E.get("ASSEMBLYAI_API_KEY", "")

JUDGE_MODEL = _E.get("SPARRY_JUDGE", "gpt-4.1-mini")
JUDGE_BACKUP = _E.get("SPARRY_JUDGE_BACKUP", "gpt-6-luna")
TUTOR_MODEL = _E.get("SPARRY_TUTOR", "gpt-6-luna")
RECHECK_MODEL = _E.get("SPARRY_RECHECK", "gpt-6.2-sol")
STT_MODEL = _E.get("SPARRY_STT", "assemblyai-stt-3-7-realtime-agent")
VOICE = _E.get("SPARRY_VOICE", "aai-tuan")

EXIT_LIMIT = 3          # leaving the screen more often than this voids the attempt
SURENESS_WAIT = 4.0     # seconds after Sparry stops talking before "not rated"
NUDGE_AFTER = 12.0      # seconds of silence before offering more time
MAX_FOLLOWUPS = 2
MAX_HINTS = 2
