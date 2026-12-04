"""Japanese source messages and their English and Spanish translations."""
import json
import os
from pathlib import Path

LANGUAGES = {"ja": "日本語", "en": "English", "es": "Español"}
MESSAGES = json.loads(Path(__file__).with_name("translations.json").read_text(encoding="utf-8"))
active = "ja"


def tr(message, **fields):
    text = message if active == "ja" else MESSAGES[message][active]
    return text.format(**fields) if fields else text


def preference_file():
    folder = Path(os.environ.get("APPDATA") or Path.home() / ".config")
    return folder / "QRCodeStudio" / "language.txt"


def load_preference():
    try:
        code = preference_file().read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        return "ja"
    return code if code in LANGUAGES else "ja"


def remember(code):
    path = preference_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, encoding="utf-8")
    except OSError:
        pass  # Keep the language usable for this session on read-only profiles.
