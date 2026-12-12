import json
from pathlib import Path
import re
import shutil
import sys


def version(value):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError(value)
    return tuple(map(int, value.split(".")))


def eligible(stage, platform, target, installed):
    data = json.loads((stage / "request.json").read_text())
    if data["platform"] != platform or data["token"] != stage.name[len(".update-"):]:
        return False
    name = data["target"]
    if not isinstance(name, str):
        return False
    if platform == "windows":
        name, target = name.casefold(), target.casefold()
    backup = "previous" if platform == "windows" else "previous.AppImage"
    if name != target or (stage / "helper.busy").exists() or (stage / backup).exists():
        return False
    requested, current = version(data["version"]), version(installed)
    if (stage / "restoredpid").is_file():
        return True
    return requested <= current and (stage / "healthy").read_text().strip() == data["version"]


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if not (root / ".update-lock").exists():
        for stage in root.iterdir():
            if stage.is_symlink() or not re.fullmatch(r"\.update-[0-9a-f]{32}", stage.name):
                continue
            try:
                if eligible(stage, *sys.argv[2:]):
                    shutil.rmtree(stage)
            except (ValueError, KeyError, TypeError, OSError):
                continue
