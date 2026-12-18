# BStack

Engineering guidance for coding agents, under design. The aim is engineer-grade output on everyday software work, on any model: turn recurring corrections into design, type, lint, and test checks before prose, and verify on real artifacts.

- [The core](core/instructions.md) is a one-line standing instruction for ordinary requests.
- [Burbi-mode](skills/burbi-mode/SKILL.md) is the entry point for engineering work. Ask the agent to use Burbi-mode by name, or invoke it explicitly. [Loading by name](docs/invocation.md) records the decision and its tests. It loads whole on each invocation. The entry and selected playbook carry essential checks from the references. A test limits their size and checks the generated text.

Development continues on `main`. Pi with DeepSeek V4.1 Flash is the first test environment because it follows wording literally.

## Try Burbi-mode in Pi

Run from the repository root with a configured DeepSeek connection. Check
`~/.pi/agent/AGENTS.md` or the corresponding file under your
`PI_CODING_AGENT_DIR` if you use a custom profile. If that profile already
loads the BStack core, use the command below.

```sh
pi --model deepseek/deepseek-flash \
  --skill skills/burbi-mode/SKILL.md
```

For a Pi profile without the core, append it for this invocation.

```sh
pi --model deepseek/deepseek-flash \
  --append-system-prompt core/instructions.md \
  --skill skills/burbi-mode/SKILL.md
```

Start an engineering request with `/skill:burbi-mode`. Burbi-mode selects a playbook for the requested outcome, opens a reference such as [Architecture](skills/burbi-mode/references/architecture.md) only when its condition applies, and uses the project's guidance to find relevant docs and checks. Ask ordinary questions as plain text.

## Test the playbooks

Run `python3 -B -m unittest discover -s tests` to check the skill and its links.
If Pi is on PATH, this also exercises the README invocations in isolated
profiles using a loopback provider with no DeepSeek credentials. The loader
check has been exercised with Pi 1.5.0. With Pi and a DeepSeek
connection configured, run `BSTACK_TEST_PI=1 python3 -B -m unittest discover -s tests -v`
for live checks. These use disposable export-worker fixtures and check the
playbook text delivered from the selected skill snapshot, the edits made, and
the fixture checks for each case. The log gives the first-action route and a
separate opening check that tolerates up to three earlier calls with no
detected writes. A combined read must deliver only playbooks allowed for that
step. A named file whose full text is missing, or a tool call without a result,
leaves that delivery unverified. The trace can miss partial reads through
indirect shell commands. Later delivered playbooks appear in the log. Fixture
checks run independently of the routing verdict.

## Compare guidance with an eval

Run the [export timing eval](docs/eval-export-timing.md) to compare how two
guidance configurations investigate the same benchmark claim. The
[field evaluations](docs/field-evals.md) exercise investigation, eval design and
a rollout status question drawn from developer sessions. The
[development evals](docs/field-evals.md#grade-development-work) replay agent-written
fixes and tests against working and broken implementations. The
[multi-part repairs](docs/field-evals.md#multi-part-repairs) add updater cleanup,
CI verification and staff order edits with an OpenCode comparison.

## Keep reference checks in sync

Edit the quoted instructions in the [state and journey](skills/burbi-mode/references/state-and-journey-verification.md)
or [project verification](skills/burbi-mode/references/project-verification.md) reference.
Run `python3 -B tests/generate_playbooks.py`, review the generated Markdown and commit
it with the source. The deployed skill needs no generator or runtime hook.

The [reliability guide](docs/reliability.md) covers full reference bundles for known
workflows, repeated field trials, negative controls and feedback for missed regressions.
[Routing and claim checks](docs/reliability.md#check-routing-and-evidence-separately)
compare English and Spanish requests and grade individual conclusions against numbered evidence.

## Delegate work

When delegation is in scope, choose the result the parent needs. A Worker produces a change, a Designer proposes a design or plan for the parent or user to evaluate, a Researcher returns sourced findings, an Advisor challenges a decision or candidate, and a Verifier exercises a behavior on a specified build. The [delegation reference](skills/burbi-mode/references/delegation.md) supplies the brief and checks. The assignment and harness determine each delegate’s tools and authority.

## Try the subagent experiment

On macOS with Pi, DeepSeek, and `claude-auto` configured, run the Worker and Advisor pilot against disposable copies of the export fixture.

```sh
BSTACK_TEST_SUBAGENTS=1 python3 -B -m unittest discover -s tests -p test_subagents.py -v
```

The pilot runs one Pi Worker and reviews the resulting patch and a seeded regression in separate Fable sessions. The parent verifies the outputs before integrating the patch into its own fixture. [Subagent research](docs/subagents-research.md)
