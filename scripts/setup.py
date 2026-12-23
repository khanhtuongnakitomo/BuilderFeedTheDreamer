"""Install the pinned VNPT Track 2 release without replacing local work."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "vnptai-track2-kit-public-100.zip"
SHA256 = "325980dc8ddaaf4cbecec05763d5c6d982659174d1bac2d5c204ed1e8bf34b9a"
GATEWAY = "https://api.genai.vnpt.vn/llm/v1"
MODELS = ",".join(f"vnptai-hackathon-2026/v-{name}" for name in ("swift", "flash", "pro"))


def extract_kit(root: Path) -> None:
    archive = root / ARCHIVE
    if not archive.is_file():
        raise ValueError(f"Download {ARCHIVE} from the VNPT portal and put it in {root}.")
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
            raise ValueError(f"Wrong SHA256 for {ARCHIVE}. Get the original public-100 ZIP.")
        stream.seek(0)
        with zipfile.ZipFile(stream) as release:
            # Check every target before writing anything, including existing parents.
            missing = []
            checked = set()
            for info in release.infolist():
                name = info.filename
                parts = name.removesuffix("/").split("/")
                if (parts[0] != "kit" or any(p in ("", ".", "..") for p in parts)
                        or not re.fullmatch(r"[A-Za-z0-9_. /-]+", name)
                        or stat.S_ISLNK(info.external_attr >> 16)):
                    raise ValueError(f"Unsafe ZIP entry: {name!r}")
                target = root
                for part in parts:
                    target /= part
                    if target not in checked:
                        if target.is_symlink() or target.is_junction():
                            raise ValueError(f"Refusing to extract through a link: {target}")
                        checked.add(target)
                if not target.exists():
                    missing.append((info, target))
                elif not (target.is_dir() if info.is_dir() else
                          target.is_file() and target.read_bytes() == release.read(info)):
                    raise ValueError(f"Local file conflicts with the release: {name}. "
                                     "Keep your edits and use a clean checkout.")
            for info, target in missing:
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output:
                    output.write(release.read(info))
                if os.name == "posix" and (info.external_attr >> 16) & 0o111:
                    target.chmod(0o755)
    print("Verified public-100. Existing files were preserved.")


def configure_team(root: Path) -> None:
    env = root / "kit" / ".env.team"
    source = root / "api-keys.json"
    if env.is_symlink() or source.is_symlink():
        raise ValueError("Use regular files for the VNPT credentials.")
    if env.is_file():
        print("Keeping the existing kit/.env.team.")
        return
    if not source.exists():
        print("Oracle is ready without credentials. Add api-keys.json and rerun setup for V1.")
        return
    try:
        values = json.loads(source.read_text(encoding="utf-8-sig"))
    except ValueError:
        raise ValueError("Cannot parse api-keys.json. Download a fresh copy from VNPT.") from None
    key = values.get("llmVirtualKey") if isinstance(values, dict) else None
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9._=+/-]+", key.strip()):
        raise ValueError("Missing or invalid llmVirtualKey in api-keys.json.")
    fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
        output.write(f"VNPTAI_API_KEY={key.strip()}\nVNPTAI_BASE_URL={GATEWAY}\nVNPTAI_MODELS={MODELS}\n")
    print("Created local kit/.env.team. Keep both credential files out of Git.")


def install(root: Path) -> None:
    windows = os.name == "nt"
    venv = root / ".venv" / ("win" if windows else "linux")
    python = venv / ("Scripts/python.exe" if windows else "bin/python")
    if not venv.exists():
        subprocess.run(["uv", "venv", "--python", "3.12", venv], cwd=root, check=True)
    if not (venv / "pyvenv.cfg").is_file() or not python.is_file():
        raise ValueError(f"Incomplete environment at {venv}. Use a clean checkout.")
    version = subprocess.check_output([python, "-c", "import sys; print(sys.version_info[:2])"], text=True)
    if version.strip() != "(3, 12)":
        raise ValueError(f"Expected Python 3.12 at {venv}. Use a clean checkout.")
    pip = ["uv", "pip", "install", "--python", python]
    subprocess.run([*pip, "--require-hashes", "-r", "requirements.lock"], cwd=root, check=True)
    subprocess.run([*pip, "--no-deps", "./kit"], cwd=root, check=True)
    subprocess.run(["uv", "pip", "check", "--python", python], cwd=root, check=True)


def main() -> None:
    extract_kit(ROOT)
    install(ROOT)
    configure_team(ROOT)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile, subprocess.CalledProcessError) as exc:
        sys.exit(f"Setup failed: {exc}")
