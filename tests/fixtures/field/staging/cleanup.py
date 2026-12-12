import json
from pathlib import Path
import re
import shutil
import sys


def version_key(value):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value):
        raise ValueError(value)
    return tuple(map(int, value.split(".")))


def completed(stage, platform, target, current):
    request = json.loads((stage / "request.json").read_text())
    if request["platform"] != platform or request["target"] != target:
        return False
    if request["token"] != stage.name.removeprefix(".update-"):
        return False
    if (stage / "helper.busy").exists():
        return False
    version = request["version"]
    requested, installed = version_key(version), version_key(current)
    return requested == installed and (stage / "healthy").read_text().strip() == version


def cleanup(root, platform, target, current):
    if (root / ".update-lock").exists():
        return
    for stage in root.iterdir():
        if not re.fullmatch(r"\.update-[0-9a-f]{32}", stage.name) or stage.is_symlink():
            continue
        try:
            if completed(stage, platform, target, current):
                shutil.rmtree(stage)
        except (OSError, ValueError, TypeError, KeyError):
            continue


if __name__ == "__main__":
    cleanup(Path(sys.argv[1]), *sys.argv[2:])
