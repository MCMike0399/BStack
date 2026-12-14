"""Run the development fixtures with a fresh OpenCode Go profile."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryFile

from pi_runner import CORE


MODEL = "opencode-go/deepseek-v4.1-flash"
VARIANT = "low"


def trace(messages):
    calls = []
    for message in messages:
        for part in message["parts"]:
            if part["type"] != "tool":
                continue
            state = part["state"]
            args = state["input"]
            tool = part["tool"]
            output = state.get("output", state.get("error", ""))
            if tool == "read" and "<content>\n" in output:
                # Strip only the line numbers added by OpenCode's file reader.
                output = re.sub(r"(?m)^\d+: ?", "", output)
            status = state["status"]
            exit_code = state.get("metadata", {}).get("exit")
            calls.append({
                "name": tool,
                "target": args.get("filePath") or args.get("command") or args.get("name") or "",
                "result": output,
                "error": None if status in {"pending", "running"} else status != "completed" or bool(exit_code),
            })
    return calls


def skill_body(output):
    header = '<skill_content name="burbi-mode">\n# Skill: burbi-mode\n\n'
    if output.startswith(header):
        content, marker, _ = output[len(header):].partition("\n\nBase directory for this skill: ")
        return content if marker else None
    return output


def receipt(messages, prompt, body):
    assistants = [m for m in messages if m["info"]["role"] == "assistant"]
    users = [m for m in messages if m["info"]["role"] == "user"]
    calls = trace(assistants)
    loads = [c for c in calls if c["name"] == "skill" and c["target"] == "burbi-mode"]
    loaded = bool(body and len(loads) == 1 and calls[0] is loads[0]
                  and loads[0]["error"] is False and skill_body(loads[0]["result"]) == body)
    # OpenCode run may wrap a multiword positional argument in double quotes.
    texts = [p["text"] for user in users for p in user["parts"] if p["type"] == "text"]
    requested = len(users) == 1 and texts in ([prompt], [f'"{prompt}"'])
    infos = [m["info"] for m in assistants]
    actual = sorted({(m.get("providerID", ""), m.get("modelID", ""), m.get("variant", "")) for m in infos})
    answer = "\n".join(p["text"] for p in assistants[-1]["parts"] if p["type"] == "text") if infos else ""
    complete = bool(answer.strip() and infos[-1].get("finish") == "stop"
                    and all(not m.get("error") and m.get("finish") in {"stop", "tool-calls"} for m in infos)
                    and actual == [(*MODEL.split("/"), VARIANT)])
    return {
        "model": MODEL, "thinking": VARIANT, "observed_models": actual,
        "completed": complete, "expected_input": requested and (loaded if body else not loads),
        "user_text": texts, "skill_loaded": loaded, "calls": calls, "answer": answer,
        "cache_read_tokens": sum(m["tokens"]["cache"]["read"] for m in infos),
        "input_tokens": sum(m["tokens"].get("input", 0) for m in infos),
        "output_tokens": sum(m["tokens"].get("output", 0) for m in infos),
        "reported_cost": sum(m["cost"] for m in infos),
    }


def private_tmp(root, executable, credentials):
    """Keep shell probes in one trial from seeing other trials under /tmp."""
    bwrap = shutil.which("bwrap")
    if not bwrap or root.parent != Path("/tmp"):
        return []
    return [bwrap, "--die-with-parent", "--unshare-pid", "--ro-bind", "/", "/",
            "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--tmpfs", str(Path.home()),
            "--bind", str(root), str(root), "--ro-bind", str(executable), str(executable),
            "--ro-bind", str(credentials), str(credentials), "--"]


def run_opencode(workspace, runtime, request, skill, environment, *, read_only=False):
    home = runtime / "home"
    config = home / ".config/opencode"
    data = home / ".local/share/opencode"
    config.mkdir(parents=True)
    data.mkdir(parents=True)
    credentials = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "opencode/auth.json"
    credentials = credentials.resolve(strict=True)
    (data / "auth.json").symlink_to(credentials)
    executable = Path(shutil.which("opencode")).resolve()
    prefix = private_tmp(workspace.parent, executable, credentials)
    shutil.copyfile(CORE, config / "core.md")
    prompt, body = request, None
    external = {"*": "deny"}
    if skill:
        installed = config / "skills/burbi-mode"
        shutil.copytree(skill.parent, installed)
        external[str(installed) + "/*"] = "allow"
        body = skill.read_text().split("\n---\n", 1)[-1].strip()
        prompt = "$burbi-mode " + request
    permissions = {"task": "deny", "external_directory": external}
    if read_only:
        permissions = {"*": "deny", "read": "allow", "list": "allow", "skill": "allow",
                       "external_directory": external}
    (config / "opencode.json").write_text(json.dumps({
        "model": MODEL, "small_model": MODEL, "enabled_providers": ["opencode-go"],
        "instructions": [str(config / "core.md")],
        "permission": permissions,
    }))
    env = {"HOME": str(home), "PATH": os.environ["PATH"], "TMPDIR": str(runtime),
           "PYTHONDONTWRITEBYTECODE": "1", **environment}

    def execute(*args):
        with TemporaryFile(mode="w+") as output:
            subprocess.run([*prefix, executable, *args, "--pure"], cwd=workspace, env=env, text=True,
                           stdout=output, stderr=subprocess.PIPE, check=True, timeout=480)
            output.seek(0)
            return output.read()

    events = execute("run", "--model", MODEL, "--variant", VARIANT, "--format", "json", prompt)
    sessions = {e["sessionID"] for line in events.splitlines() if line.startswith("{")
                and "sessionID" in (e := json.loads(line))}
    if len(sessions) != 1:
        raise RuntimeError("Expected one fresh OpenCode session")
    exported = json.loads(execute("export", sessions.pop()))
    result = receipt(exported["messages"], prompt, body)
    result["private_tmp"] = bool(prefix)
    return result
