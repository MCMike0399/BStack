"""Compile quoted instructions from references into the portable skill."""

import argparse
from pathlib import Path
import re
import shutil


SKILL = Path(__file__).resolve().parents[1] / "skills/burbi-mode"
# Topic -> (authoritative reference, destinations). Order is the reading order.
STATE = "state-and-journey-verification"
TOPICS = {
    "Transitions": (STATE, ("SKILL",)),
    "Recovery": (STATE, ("bug-fix", "feature", "investigation", "migration", "verification", "review")),
    "Regression tests": (STATE, ("bug-fix", "feature")),
    "Evidence": ("project-verification", ("investigation", "verification", "review")),
    "Release checks": ("project-verification", ("feature", "investigation", "migration", "verification", "review")),
}
QUOTE = re.compile(r"> \*\*([\w ]+)\.\*\* \S.*")
RESERVED = re.compile(r"^[ \t]*>[^\S\n]*\*\*([^*\n]+)\.\*\*", re.M)
START = "<!-- generated -->\n"
END = "<!-- end -->\n\n"


def instructions(root=SKILL):
    result = {}
    for path in sorted((root / "references").glob("*.md")):
        text = path.read_text()
        for match in RESERVED.finditer(text):
            topic = " ".join(match[1].split())
            if topic not in TOPICS:
                continue
            quote = text[match.start():].split("\n\n", 1)[0].removesuffix("\n")
            if (path.stem != TOPICS[topic][0] or topic in result
                    or topic != match[1] or not QUOTE.fullmatch(quote)):
                raise ValueError(f"{path}: expected one nonempty single-line source for {topic}")
            result[topic] = quote
    if result.keys() != TOPICS.keys():
        raise ValueError(f"Missing instructions: {sorted(TOPICS.keys() - result.keys())}")
    return result


def changes(root=SKILL):
    sections = instructions(root)
    books = {p.stem: p for p in (root / "playbooks").glob("*.md")}
    books["SKILL"] = root / "SKILL.md"
    wanted = {name: [] for name in books}
    for topic, (_, destinations) in TOPICS.items():
        for name in destinations:
            wanted[name].append(sections[topic])
    for name, path in books.items():
        original = path.read_text()
        # Only this contiguous block immediately after the heading is generated.
        header = "## Open a reference" if name == "SKILL" else original.splitlines()[0]
        before, marker, rest = original.partition(header + "\n\n")
        if not marker:
            raise ValueError(f"Missing heading in {path}")
        if START in original or END in original:
            if original.count(START) != 1 or original.count(END) != 1 or not rest.startswith(START):
                raise ValueError(f"Invalid generated block in {path}")
            block, sep, rest = rest[len(START):].partition(END)
            quotes = [QUOTE.fullmatch(q) for q in block.rstrip().split("\n\n")]
            if not sep or any(not q or q[1] not in TOPICS for q in quotes):
                raise ValueError(f"Unexpected text in generated block in {path}")
        if any(" ".join(m[1].split()) in TOPICS for m in RESERVED.finditer(before + marker + rest)):
            raise ValueError(f"Unmarked generated instruction in {path}")
        section = START + "\n\n".join(wanted[name]) + "\n" + END if wanted[name] else ""
        expected = before + marker + section + rest
        if original != expected:
            yield path, expected


def bundle(destination, names, root=SKILL):
    """Create an isolated invocation profile for a workflow with known dependencies."""
    if list(changes(root)):
        raise ValueError("Regenerate the portable playbooks first")
    references = {p.stem: p for p in (root / "references").glob("*.md")}
    if not names or not set(names) <= references.keys() or len(names) != len(set(names)):
        raise ValueError("Select distinct reference filenames without the .md extension")
    if destination.resolve().is_relative_to(root.resolve()):
        raise ValueError("Keep the invocation profile outside the skill")
    target = destination / "burbi-mode"
    shutil.copytree(root, target)
    with (target / "SKILL.md").open("a") as entry:
        entry.write("\n## Included references\n\n"
                    "Treat the following files as already open. Apply each only when its condition "
                    "holds. Resolve its links relative to the named source file.\n")
        for name in names:
            entry.write(f"\nSource file `references/{name}.md`\n\n")
            entry.write((target / "references" / f"{name}.md").read_text())
    return target / "SKILL.md"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale output without writing")
    parser.add_argument("--bundle", type=Path, help="Write a separate skill under this directory")
    parser.add_argument("--reference", action="append", help="Include this full reference in the bundle")
    args = parser.parse_args()
    if args.bundle or args.reference:
        if not (args.bundle and args.reference) or args.check:
            parser.error("Use --bundle with --reference and without --check")
        print(bundle(args.bundle, args.reference))
        return
    stale = list(changes())
    for path, content in stale:
        print(path.relative_to(SKILL))
        if not args.check:
            path.write_text(content)
    if args.check and stale:
        raise SystemExit("Outdated guidance. Run python3 -B tests/generate_playbooks.py")


if __name__ == "__main__":
    main()
