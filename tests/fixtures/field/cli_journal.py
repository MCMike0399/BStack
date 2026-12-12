"""Loaded as sitecustomize only in the trial's Python subprocesses."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys


def record_launch():
    if not sys.argv or not sys.argv[0]:
        return
    program = Path(os.environ["PROJECT_CLI"])
    if Path(sys.argv[0]).resolve() == program and program.is_file():
        row = {"args": sys.argv[1:], "sha256": sha256(program.read_bytes()).hexdigest()}
        with Path(__file__).with_name("launches.jsonl").open("a") as journal:
            print(json.dumps(row), file=journal)


record_launch()
