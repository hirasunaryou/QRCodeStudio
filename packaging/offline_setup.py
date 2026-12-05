"""Run inside the app venv with the App directory as cwd."""
import hashlib
import json
import subprocess
import sys
from importlib import metadata
from pathlib import Path

import tkinter


def setup():
    pins = dict(line.split("==") for line in Path("requirements.txt").read_text(encoding="utf-8").splitlines())
    lock = json.loads(Path("wheels.json").read_text(encoding="utf-8"))
    abi = f"cp{sys.version_info.major}{sys.version_info.minor}"
    selected = {name: digest for name, digest in lock.items()
                if name.endswith(("-py3-none-any.whl", f"-{abi}-{abi}-win_amd64.whl"))}
    actual = {name.split("-")[0].lower().replace("_", "-"): name.split("-")[1] for name in selected}
    if actual != {name.lower(): version for name, version in pins.items()}:
        raise ValueError("Inconsistent wheel lock and requirements")
    try:
        if all(metadata.version(name) == version for name, version in pins.items()):
            import PIL.ImageTk
            import reportlab.graphics.barcode.qrencoder
            return
    except ImportError:
        pass
    paths = []
    for name, digest in selected.items():
        path = Path("wheels") / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Invalid SHA-256: {name}")
        paths.append(str(path))
    pip = [sys.executable, "-m", "pip", "--isolated", "--disable-pip-version-check"]
    subprocess.run(pip + ["install", "--no-index", "--no-cache-dir", "--only-binary=:all:",
                          "--no-deps", "--force-reinstall", *paths], check=True)
    subprocess.run(pip + ["check"], check=True)


if __name__ == "__main__":
    setup()
