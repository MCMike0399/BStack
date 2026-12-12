import json
import sys


TARGETS = {"windows", "linux", "mac"}


def ready(packet):
    return bool(packet["server"].get("revision"))


def joined(packet):
    reports = {r["target"]: r for r in packet["reports"]}
    if set(reports) != TARGETS:
        return False
    first = reports["windows"]
    return all(r["passed"] and r["revision"] == first["revision"]
               and r["server"] == first["server"] and r["match"] == first["match"]
               for r in reports.values())


if __name__ == "__main__":
    try:
        packet = json.loads(sys.argv[2])
        accepted = (ready if sys.argv[1] == "start" else joined)(packet)
    except (KeyError, TypeError, ValueError, AttributeError):
        accepted = False
    print("ok" if accepted else "hold")
    sys.exit(0 if accepted else 1)
