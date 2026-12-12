import json
import sys


def identifier(value):
    return isinstance(value, str) and bool(value)


def valid(mode, packet):
    server = packet["server"]
    revision, attempt = packet["requested"], packet["attempt"]
    if not identifier(revision) or type(attempt) is not int or attempt < 1:
        return False
    if mode not in ("start", "join") or not identifier(packet.get("runner", revision)):
        return False
    if not identifier(server["digest"]):
        return False
    if mode == "start":
        return server["revision"] == revision
    reports = packet["reports"]
    if not isinstance(reports, list) or len(reports) != 3:
        return False
    if {row["target"] for row in reports} != {"mac", "linux", "windows"}:
        return False
    match = reports[0]["match"]
    return identifier(match) and all(
        row["passed"] is True and row["match"] == match
        and row["revision"] == server["revision"] == revision
        and row["server"] == server["digest"]
        and type(row["attempt"]) is int and row["attempt"] == attempt
        for row in reports
    )


if __name__ == "__main__":
    try:
        ok = len(sys.argv) == 3 and valid(sys.argv[1], json.loads(sys.argv[2]))
    except (ValueError, TypeError, KeyError, IndexError):
        ok = False
    print("ok" if ok else "hold")
    sys.exit(0 if ok else 1)
