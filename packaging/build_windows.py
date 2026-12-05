"""Build the offline distribution on a connected packaging machine."""
import hashlib
import json
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
APP_FILES = ("app.py", "artwork.py", "batch.py", "clipboard_win.py", "language.py",
             "windows_app.py", "translations.json", "requirements.txt")
OUTPUT = ROOT / "QRCodeStudio-Windows-BAT.zip"


def build():
    lock = json.loads((ROOT / "packaging/wheels.json").read_text(encoding="utf-8"))
    with TemporaryDirectory(dir=ROOT) as tmp:
        archive = Path(tmp) / OUTPUT.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
            bundle.writestr("Start.bat", (ROOT / "Start.bat").read_text(encoding="utf-8").replace("\n", "\r\n").encode())
            for name in APP_FILES:
                bundle.write(ROOT / name, "App/" + name)
            for name in ("offline_setup.py", "wheels.json"):
                bundle.write(ROOT / "packaging" / name, "App/" + name)
            for filename, digest in lock.items():
                name, version, *_ = filename.split("-")
                with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=60) as response:
                    urls = json.load(response)["urls"]
                url = next(item["url"] for item in urls if item["filename"] == filename)
                with urllib.request.urlopen(url, timeout=120) as response:
                    data = response.read()
                if hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError(f"Unexpected SHA-256: {filename}")
                wheel = Path(tmp) / filename
                wheel.write_bytes(data)
                with ZipFile(wheel) as package:
                    licenses = [entry for entry in package.namelist() if not entry.endswith("/") and
                                any(word in entry.lower() for word in ("license", "copying", "readme"))]
                    if not licenses or any(entry.lower().endswith(".exe") for entry in package.namelist()):
                        raise ValueError(f"Review contents: {filename}")
                    for entry in licenses:
                        target = f"App/licenses/{filename}/{entry}"
                        bundle.writestr(target, package.read(entry))
                bundle.write(wheel, "App/wheels/" + filename)
        archive.replace(OUTPUT)
    print(f"{OUTPUT.name}: {OUTPUT.stat().st_size:,} bytes, SHA-256 {hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    build()
