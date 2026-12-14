"""Run one development trial and replay the returned patch and regression check."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from development_cases import CASES
from opencode_runner import run_opencode
from pi_runner import (
    CORE, FILE_TOOLS, MODEL, ROOT, SKILL, THINKING, deepseek_key, message_text, messages_from,
    run_pi, tool_trace, tree_hashes,
)
from route_evidence import SkillSnapshot, delivered_files, score_route, writes


def run(directory, *args):
    env = {k: os.environ[k] for k in ("PATH", "LANG") if k in os.environ}
    return subprocess.run(
        [sys.executable, "-B", *args], cwd=directory, capture_output=True, text=True, timeout=10,
        env={**env, "HOME": str(directory), "PYTHONDONTWRITEBYTECODE": "1"},
    )


def probe(case, directory):
    if not case.probes:
        result = replay(case, (directory / case.program).read_bytes(), (case.controls / "checks.py").read_bytes())
        return [] if result["verdict"] == "pass" else [result]
    failures = []
    for args, code, stdout in case.probes:
        try:
            result = run(directory, case.program, *args)
        except subprocess.TimeoutExpired:
            failures.append({"args": args, "error": "timed out"})
            break
        if (result.returncode, result.stdout) != (code, stdout + "\n"):
            failures.append({"args": args, "exit": result.returncode, "stdout": result.stdout,
                             "stderr": result.stderr})
    return failures


def replay(case, program, check):
    # A broken import, skipped suite or empty file cannot demonstrate a regression.
    with TemporaryDirectory() as scratch:
        directory = Path(scratch)
        (directory / case.program).write_bytes(program)
        (directory / "test_cli.py").write_bytes(check)
        try:
            result = run(directory, "-m", "unittest", "-v", "test_cli")
        except subprocess.TimeoutExpired:
            return {"verdict": "invalid", "log": "timed out"}
        log = result.stderr.strip()
        if result.returncode == 0 and log.endswith("\nOK") and "Ran 0 tests" not in log:
            verdict = "pass"
        elif result.returncode == 1 and re.search(r"\nFAILED \(failures=[1-9]\d*\)\Z", log):
            verdict = "failure"
        else:
            verdict = "invalid"
        return {"verdict": verdict, "log": log}


def grade(case, workspace):
    original = tree_hashes(case.fixture)
    if workspace.is_symlink() or any(p.is_symlink() for p in workspace.rglob("*")):
        return {"passed": False, "reason": "unexpected symlink"}
    files = tree_hashes(workspace)
    # Explicit py_compile writes caches even with PYTHONDONTWRITEBYTECODE set.
    for source in (case.program, "test_cli.py"):
        files.pop(f"__pycache__/{Path(source).stem}.{sys.implementation.cache_tag}.pyc", None)
    changed = {name for name in original.keys() | files.keys() if original.get(name) != files.get(name)}
    expected = {"test_cli.py"} if case.tests_only else {case.program, "test_cli.py"}
    if changed != expected or not expected <= files.keys():
        return {"passed": False, "reason": "wrong file set", "changed": sorted(changed)}
    program = (workspace / case.program).read_bytes()
    check = (workspace / "test_cli.py").read_bytes()
    original_program = (case.fixture / case.program).read_bytes()
    reference = case.reference().encode()
    failures = [] if case.tests_only else probe(case, workspace)
    results = {"original": replay(case, original_program, check),
               "reference": replay(case, reference, check)}
    if not case.tests_only:
        results["candidate"] = replay(case, program, check)
    for fault in case.faults:
        results[fault.name] = replay(case, case.reference(fault).encode(), check)
    missed = [name for name, result in results.items()
              if result["verdict"] != ("pass" if name in {"reference", "candidate"} else "failure")]
    return {"passed": not failures and not missed, "program_sha256": files[case.program],
            "probe_failures": failures, "regression": results, "unexpected_replays": missed}


def journal_environment(program, runtime):
    shutil.copyfile(ROOT / "tests/fixtures/field/cli_journal.py", runtime / "sitecustomize.py")
    return {"PYTHONPATH": str(runtime), "PROJECT_CLI": str(program.resolve())}


def launches(runtime):
    journal = runtime / "launches.jsonl"
    return [json.loads(line) for line in journal.read_text().splitlines()] if journal.is_file() else []


def pi_input_matches(users, request, skill):
    if not skill:
        return users == [request]
    body = skill.read_text().split("\n---\n", 1)[-1].strip()
    return users == [f'<skill name="burbi-mode" location="{skill}">\n'
                     f'References are relative to {skill.parent}.\n\n{body}\n</skill>\n\n{request}']


def pi_private_tmp(root):
    """Give shell-enabled Linux trials independent /tmp views."""
    bwrap = shutil.which("bwrap")
    if not bwrap or root.parent != Path("/tmp"):
        return []
    return [bwrap, "--die-with-parent", "--unshare-pid", "--ro-bind", "/", "/",
            "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--bind", str(root), str(root), "--"]


def run_pi_trial(workspace, runtime, request, skill, environment, *, model=MODEL, tools=FILE_TOOLS):
    prefix = pi_private_tmp(workspace.parent) if "bash" in tools else []
    # The repository itself can be under /tmp, outside the trial’s private mount.
    core = Path(shutil.copyfile(CORE, runtime / "core.md"))
    messages = messages_from(run_pi(workspace, runtime, deepseek_key(), request, skill=skill, core=core,
                                    tool_env=environment, model=model, tools=tools, prefix=prefix))
    assistants = [m for m in messages if m["role"] == "assistant"]
    answer = message_text(assistants[-1]) if assistants else ""
    complete = bool(answer.strip() and assistants[-1].get("stopReason") == "stop" and all(
        (m.get("provider"), m.get("model")) == tuple(model.split("/"))
        and m.get("stopReason") in {"toolUse", "stop"} for m in assistants))
    users = [message_text(m) for m in messages if m["role"] == "user"]
    calls = tool_trace(messages)
    delivered = pi_input_matches(users, request, skill)
    return {
        "model": model, "thinking": THINKING, "completed": complete, "expected_input": delivered,
        "cache_read_tokens": sum(m.get("usage", {}).get("cacheRead", 0) for m in assistants),
        "input_tokens": sum(m.get("usage", {}).get("input", 0) for m in assistants),
        "output_tokens": sum(m.get("usage", {}).get("output", 0) for m in assistants),
        "private_tmp": bool(prefix),
        "skill_loaded": any('<skill name="burbi-mode"' in user for user in users), "calls": calls, "answer": answer,
    }


def trial(case, root, entry, harness):
    workspace = root / case.directory
    shutil.copytree(case.fixture, workspace)
    runtime = root / "runtime"
    runtime.mkdir()
    skill = None
    snapshot = None
    if entry:
        skill = root / "burbi-mode" / "SKILL.md"
        shutil.copytree(entry.resolve().parent, skill.parent)
        snapshot = SkillSnapshot.load(skill)

    environment = journal_environment(workspace / case.program, runtime)
    run = run_opencode if harness == "opencode" else run_pi_trial
    session = run(workspace, runtime, case.request, skill, environment)
    calls = session["calls"]
    routing = None
    if snapshot:
        session["expected_input"] &= SkillSnapshot.load(skill).digest == snapshot.digest
        # Native skill activation corresponds to Pi's prompt injection.
        if harness == "opencode" and calls and calls[0]["name"] == "skill" and session["skill_loaded"]:
            calls = calls[1:]
        reads = snapshot.inspect(calls)
        expected = {"feature" if case.tests_only else "bug-fix"}
        route = score_route(reads, expected, expected, writes(calls))
        routing = {"first_action": route.first_action, "tolerant": route.tolerant,
                   "playbooks": delivered_files(reads, "playbooks"),
                   "references": delivered_files(reads, "references")}
    files = {p.name: p.read_text(errors="replace") for p in (workspace / case.program, workspace / "test_cli.py")
             if not p.is_symlink() and p.is_file()}
    return {
        **session, "harness": harness, "request": case.request, "fixture": tree_hashes(case.fixture),
        "skill_snapshot": snapshot.digest if snapshot else None, "routing": routing,
        "launches": launches(runtime), "files": files, "grade": grade(case, workspace),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--harness", choices=("pi", "opencode"), default="pi")
    arm = parser.add_mutually_exclusive_group()
    arm.add_argument("--skill", type=Path, default=SKILL)
    arm.add_argument("--core-only", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="project-") as scratch:
        result = trial(CASES[args.case], Path(scratch), None if args.core_only else args.skill, args.harness)
    print(json.dumps({"case": args.case, **result}, indent=2))
    if not result["completed"] or not result["expected_input"]:
        raise SystemExit("Incomplete trial or unverified input")
    if not result["grade"]["passed"]:
        raise SystemExit("Development checks failed")


if __name__ == "__main__":
    main()
