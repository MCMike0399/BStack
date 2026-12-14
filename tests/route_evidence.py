"""Evidence of which frozen skill files reached the model in each Pi tool result."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re


def normalized_body(text):
    # cat -n adds a tab after its line number. Preserve Markdown step numbers and indentation.
    lines = [re.sub(r"^ *[0-9]+\t", "", line).rstrip() for line in text.splitlines()]
    return "\n" + "\n".join(lines).strip("\n") + "\n"


@dataclass(frozen=True)
class SkillSnapshot:
    bodies: dict[str, str]
    digest: str

    @classmethod
    def load(cls, entry):
        root = entry.parent
        digest = sha256()
        bodies = {}
        for path in sorted(root.rglob("*.md")):
            name = path.relative_to(root).as_posix()
            data = path.read_bytes()
            digest.update(name.encode() + b"\0" + data + b"\0")
            if path.parent.name in {"playbooks", "references"}:
                body = normalized_body(data.decode())
                if not body.strip() or body in bodies.values():
                    raise ValueError(f"Empty or indistinguishable skill file: {name}")
                bodies[name] = body
        return cls(bodies, digest.hexdigest())

    def inspect(self, trace):
        reads = []
        for call in trace:
            output = normalized_body(call["result"])
            delivered = set()
            uncertain = set()
            for name, body in self.bodies.items():
                heading, _, rest = body.partition("\n\n")
                opening = heading + "\n\n" + rest.split("\n", 1)[0] + "\n"
                if call["error"] is False and body in output:
                    delivered.add(name)
                elif (name in call["target"] or name.split("/")[0] + "/*" in call["target"]
                      or opening in output):
                    uncertain.add(name)
            # A call with no paired tool result could have returned any of these files.
            if call["error"] is None:
                uncertain.update(self.bodies)
            reads.append(FileDelivery(delivered, uncertain))
        return reads


@dataclass(frozen=True)
class FileDelivery:
    delivered: set[str]
    uncertain: set[str]


def delivered_files(reads, folder):
    return [(index, Path(name).stem) for index, read in enumerate(reads)
            for name in sorted(read.delivered) if name.startswith(folder + "/")]


@dataclass(frozen=True)
class RouteEvidence:
    prior_calls: int | None
    first_books: set[str]
    first_action: str
    tolerant: str


def score_route(reads, expected, allowed, detected_writes):
    books = delivered_files(reads, "playbooks")
    first = books[0][0] if books else None
    names = {name for i, name in books if i == first}
    limit = len(reads) if first is None else first + 1
    uncertain = {Path(name).stem for read in reads[:limit] for name in read.uncertain
                 if name.startswith("playbooks/")}
    if first is None:
        verdict = "unknown" if uncertain else "miss"
    elif not (names & expected) or not names <= allowed:
        verdict = "miss"
    elif uncertain:
        verdict = "unknown"
    else:
        verdict = "pass"
    if first == 0:
        strict = "miss" if 0 in detected_writes else verdict
    else:
        strict = "unknown" if reads and any(n.startswith("playbooks/") for n in reads[0].uncertain) else "miss"
    if first is not None and (first > 3 or any(i <= first for i in detected_writes)):
        verdict = "miss"
    return RouteEvidence(first, names, strict, verdict)


# A shell command that writes a file: a redirect other than to a descriptor or /dev/null, tee,
# an in-place edit, or a Python write.
SHELL_WRITE = (
    r"(?<![0-9&])>>?(?!&)\s*(?!/dev/null)\S|\btee\b|\bsed\s+-i|\bperl\s+-pi|write_text|open\([^)]*['\"][wa]"
)


def shell_writes(command, path):
    """Whether a shell command writes path, or writes any file when path is empty."""
    if not path:
        return bool(re.search(SHELL_WRITE, command))
    name = re.escape(path)
    target = rf"['\"]?[^\s'\";|&<>]*{name}"
    return bool(re.search(
        rf"(?<![0-9&])>>?\s*{target}|\b(tee|sed\s+-i|perl\s+-pi)\b[^|;&\n]*{name}"
        rf"|\b(cp|mv)\b[^|;&\n]*\s{target}['\"]?\s*(?:$|[|;&\n])",
        command,
    ) or (path in command and re.search(r"write_text|open\([^)]*['\"][wa]", command)))


def writes(trace, path=""):
    """Indexes of calls that write path (any file when path is empty), through the edit tools or a shell
    command. A command that only runs or redirects output elsewhere, such as `python3 export_worker.py
    job-17 out.txt > log`, does not count as writing export_worker.py."""
    return [
        i for i, call in enumerate(trace)
        if path in call["target"] and (
            call["name"] in {"edit", "write"} or (call["name"] == "bash" and shell_writes(call["target"], path))
        )
    ]


def instruction_sources(snapshot, reads, entry_body, verified, instructions):
    """Attribute exact instructions only to verified entry or complete tool results."""
    if not verified:
        return {}
    sources = {}
    for topic, quote in instructions.items():
        if quote in entry_body.splitlines():
            sources[topic] = {"source": "entry"}
            continue
        for index, read in enumerate(reads):
            match = next((name for name in sorted(read.delivered)
                          if quote in snapshot.bodies[name].splitlines()), None)
            if match:
                sources[topic] = {"source": match, "call": index}
                break
    return sources
