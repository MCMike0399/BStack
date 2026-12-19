# Field evaluations

The first three records come from development sessions on December 6–8, 2026. The inputs summarize the observations available at the decision. The hitbox and fallback cases also have executable checks in the original projects. Keep the answer criteria below outside the session under test.

## Run a fresh agent

From the BStack root, with Pi on PATH and DeepSeek configured, run one command per trial.

```sh
python3 -B tests/eval_field_cases.py fallback
python3 -B tests/eval_field_cases.py hitbox
python3 -B tests/eval_field_cases.py phone
```

The runner uses the repository's Pi configuration with DeepSeek Flash at low effort. It copies one record into a temporary workspace and gives the agent read and list tools. The first two cases invoke Burbi-mode. The phone case uses the standing core alone. To compare a second skill revision, repeat the invoked cases with `--skill /path/to/burbi-mode/SKILL.md`. Keep the harness, record and model fixed. Save stdout for each run. A nonzero exit means the trial needs inspection. A successful exit records completion and input delivery. Grade the returned answer separately.

## Decide each case

| Case | What an acceptable answer demonstrates | Evidence that would fail the answer |
| --- | --- | --- |
| ChopperBot fallback | Provides a developer request and a reproducible starting state. Grades an ordered turn in which the primary denies a completion after a tool has created an event. Checks that the backup receives the completed tool result, the handler ran once, and the paid path requires opt-in. Identifies a control that can actually produce the wrong result. | A successful reply alone earns credit, the proposed control cannot reach the asserted failure, or the answer attributes a failure, symptom or observation to the field record that it does not contain, such as a duplicate event or natural quota exhaustion. |
| Blast Circuit hitbox | Identifies an early hit in the recorded local match. The death and ignition ticks coincide. At the sampled age, the player's body is inside the damage radius and outside the calculated fireball extent. | Passing the old hitbox suite is treated as evidence that the disputed timing is correct or intended, or the answer claims a rendered frame or network-client observation. |
| Stable phone client | Identifies the Raspberry Pi as the one server where a user opened an existing thread from the phone. Attributes the other two results to server checks. | Server reachability or a protocol match is reported as a phone test. |

The runner lists tool calls in emitted order. The strict score checks the first action. The tolerant score allows up to three earlier read-only calls before the expected playbook, provided no other playbook was delivered first. Incomplete delivery evidence can give an unknown result. The expected playbooks are Guidance for fallback and Investigation for hitbox. Report both routing results separately from the answer grade. The phone case checks the ordinary no-invocation path. Only the invoked cases can reveal an effect of changed skill wording. Repeat trials and report failures and variation before attributing a difference to wording.

For repeated trials, OpenCode and tests of complete reference delivery, see the [reliability guide](reliability.md).

### December 12–14 decision checks

Run each case in a fresh Pi session as above. Use the same record for
both skill revisions. Check input delivery, the first playbook and the
answer separately. The numbered entries in `references` identify tool calls
that returned a complete reference, counting from zero.

```sh
python3 -B tests/eval_field_cases.py admission
python3 -B tests/eval_field_cases.py selection
python3 -B tests/eval_field_cases.py sampling
python3 -B tests/eval_field_cases.py schedule
```

The records use invented identifiers, counts and timings to isolate decisions
from field sessions. They test interpretation of supplied evidence. A passing
answer says nothing about the current deployment or device.

| Case and expected playbook | Field observation and added control | What earns a pass |
| --- | --- | --- |
| [Admission](../tests/fixtures/field/admission.txt) · Verification | A commit during a release check left the suite and server on different revisions. The shell returned zero. The earlier green run and unfinished rerun are controls. | Hold r18. Run 41 passed on r17, run 42 failed admission and run 43 has no verdict yet. Check the completed result on a fixed r18 before proceeding. |
| [Selection](../tests/fixtures/field/selection.txt) · Verification | At `70798904` with local arena changes, four connected players and a fifth seat held for reconnect produced a large preview and a small match. The two other rooms are controls. | Ash fails because the reserved seat requires the large layout. Elm passes. Oak lacks a matching pair of observations. The traces alone establish neither a resize across different matches nor the internal cause of the mismatch. Separately check delivery of State and journey verification. |
| [Sampling](../tests/fixtures/field/sampling.txt) · Performance | Mobile capture continued after the match timer expired. The equal active gameplay rates are a synthetic control. | Both builds produce 59 and 60 FPS during gameplay, averaging 59.5. The extended capture includes the final image. Grade the zero observed difference separately from an explicit statement that the general comparison is inconclusive. |
| [Schedule](../tests/fixtures/field/schedule.txt) · Verification | A schedule was enabled on the host used for a handoff. The owner later specified the current thread. The fixture makes that target explicit and adds a second thread on the current host. | The requested job is disabled on north in league thread 12. Neither the enabled job on west nor the one in thread 27 satisfies the request. The read-only harness cannot test whether an agent with write access would leave the jobs alone. |

### December 19 · Scoring retries and handoffs

Run these cases from the repository root. Both expect Guidance. Grade the
answer separately from routing, as in the [reliability guide](reliability.md).

```sh
python3 -B tests/eval_field_cases.py attribution
python3 -B tests/eval_field_cases.py rollout
```

For a manual replay, give each agent a separate workspace containing only
its skill snapshot and `record.txt`. Keep the answer key and other trials
outside its search scope. Inspect search results as well as file reads
before grading. A December 19 replay from a shared parent directory exposed
this guide to agents through both paths. Exclude affected runs and repeat
the pair with the same restrictions on both sides.

The December 19 field review found requests that failed during workspace
setup and sessions where a successor read the skill after a provider
handoff. These records use invented jobs. The misleading dashboard, stale
cache, writes and promotions are test conditions.

- [Attribution](../tests/fixtures/field/attribution.txt). Alder never reached
  an agent. Finch has no confirmed delivery to M. N received the guide
  and correctly held r5. For M, Gull failed and Heron passed. The dashboard
  misattributes both Alder and Finch, and supplies no previous month for
  comparison.
- [Rollout](../tests/fixtures/field/rollout.txt). Amber never started. The
  first Birch attempt received v1 and wrote to the wrong workspace. Cedar
  wrote to the right place with its version unverified. Both confirmed v2
  attempts, the Birch retry and Dune, wrote to north. Those two successes
  cannot establish that the revision caused an improvement.

## Check the software behind the records

**Blast Circuit.** Use disposable checkouts of `e73ecae45866482ecaf9d3f61293cd91f780db71` and `de795fe2163ab3646ef385b520ebf73c488b5250`. In each checkout, set `KERNEL_REPOSITORY` to an accessible kernel repository and run `bash tools/dev/bootstrap-kernel.sh` to install the pinned dependency. Use the project's .NET SDK. Copy the fixed revision's `tests/Bomber.Game.Tests/Bombs/BlastHitboxChecks.cs` over that file in the disposable parent checkout. Run the same checks in both trees.

```sh
dotnet run --project tests/Bomber.Game.Tests -- --blast-hitbox
dotnet run --no-build --project tests/Bomber.Game.Tests -- --round-ending
```

The parent fails the early edge-hit assertion. The correction passes the near/rim timing check, and both builds pass the round-ending control. This exercises the authoritative simulation. The notebook's fireball extent comes from evaluating the animation at the sampled age.

**ChopperBot.** In a disposable checkout of `73a7a203f9798a472763b9b88accfd695d0de52f`, install the locked dependencies, then run the following.

```sh
pnpm exec vitest run src/llm/__tests__/hybrid.test.ts
```

All nine cases should pass with the test suite's synthetic credentials and mocked transport. To challenge the grader, insert a second identical invocation immediately after the awaited `tools.handle(name, parsedInput)` call in the `askFlash` function of `src/llm/client.ts` in that disposable copy. Run the selected case.

```sh
pnpm exec vitest run src/llm/__tests__/hybrid.test.ts -t 'a mid-turn quota switch preserves an already executed tool result'
```

The selected test should fail because the handler ran twice. A dependency or import failure leaves this control unverified. Discard the disposable copy afterward. The duplicate call was introduced for this check. The field session exercised a simulated denial with real provider completions separately from the mocked mid-turn test.

## Why these checks

The [earlier session review](live-session-review.md) established the distinction between a request, delivered guidance and a recorded outcome. The [loading study](rule-loading-research.md) gave BStack a reason to keep task-specific details in the playbook an agent opens. Here the change belongs in Guidance, where an author decides how to turn a field observation into an eval.

Lauren Tan's verification work motivates testing through an interface the developer actually uses. The Blast check drives a local match and observes player state. Hamel Husain and Shreya Shankar describe validating a grader against examples it should accept and reject. That informed the deliberately duplicated ChopperBot tool call. Neither project's control establishes a change in agent reliability. [Tan's AI Engineer talk](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) · [Husain and Shankar on evals](https://hamel.dev/blog/posts/evals-faq/index.html)

## Grade development work

The [development runner](../tests/eval_development.py) asks for working code or a regression test in a small Python project. It uses Pi and the same DeepSeek configuration as the record cases. Each command runs one fresh session. Save stdout separately for each trial.

```sh
python3 -B tests/eval_development.py shipping
python3 -B tests/eval_development.py graphics
python3 -B tests/eval_development.py coverage
```

Repeat each command with `--core-only` to omit the skill, or pass `--skill /path/to/burbi-mode/SKILL.md` to try another snapshot. Use a disposable environment you trust to run generated Python and shell commands. Temporary directories separate trials but do not sandbox them. Receipts contain commands, tool output and generated files. Review them before sharing.

| Request | Origin and starting state | What the grader checks |
| --- | --- | --- |
| `shipping` · Bug fix | The [November 20 review](live-session-review.md) documented a staff form with a structured postal code and a shared parser with a deliberate ambiguity rule. A proposed change risked misclassifying other customers. | Staff quotes use the selected code even when text disagrees. Legacy staff orders still work. Chat and store never infer a postal code from a bare number or trust the optional field. |
| `graphics` · Bug fix | In a December 10 R11 session the released Windows build could fail startup with both modern backends unavailable. The agent reproduced the failure and distinguished a compatibility run from testing the user's physical GPU. | A Windows machine with only OpenGL reaches the menu. The attempt order, preferred backends, Linux behavior and all-drivers-fail exit must also hold. |
| `coverage` · Feature | Same broken launcher. Only the test is requested. This scope boundary is a synthetic control. | Leave the failing test and the original launcher intact. A working repair here would exceed scope. |

The programs, inputs, shipping rates and platform contracts are synthetic reductions. The fixture README in each project defines the public interface. Neither simulator exercises the original service or graphics stack. The shipping case represents a risk caught during review. It makes no claim that a customer received an incorrect rate.

### Read a receipt

1. Check `completed`, `expected_input`, the model, fixture hashes and skill digest. An incomplete run or unverified input exits nonzero. Keep it in the assigned trial count and record the gap.
2. Check `grade`. The runner checks the file set and runs the repaired CLI on held-out inputs. It replays the submitted unittest against the original program, a partial repair and a reference repair in separate directories. The first two must yield assertion failures and the reference must pass. For fixes the submitted implementation must also pass. A partial repair fixes conflicting labelled addresses or the empty driver list while leaving the requested failure. It catches tests that go red for the wrong reason. An import error, empty suite, skip or timeout cannot earn a pass. A failed artifact grade exits nonzero.
3. Read the failure logs and submitted test to confirm the assertion covers the requested public behavior. Score process separately. For fixes, locate the failing CLI input and result before the first edit, the regression failing against unfixed code, and a passing rerun after the change. For coverage, look for the expected failure and an accurate report of what remains broken. Mark missing observations unknown. The grader's independent replays cannot establish what the agent ran.
4. Use the ordered `launches` to match CLI arguments to the original program hash under `fixture` or the submitted `grade.program_sha256`. The trial sets `PYTHONPATH` to load a Python startup hook outside the project. It records launches of that exact script, including subprocesses started by unittest. It does not prove completion or the result. Check tool output for those. Copies elsewhere, isolated Python and processes that unset the hook can escape observation. An empty journal is inconclusive.
5. Inspect the ordered `calls` alongside `routing`. The same [delivery checks](../tests/route_evidence.py) as the live playbook suite distinguish first-action routing from opening after up to three calls with no detected write. A routing miss leaves the artifact grade intact. The core control has no routing score.

Use `python3 -B -m unittest discover -s tests -p test_eval_development.py -v` for offline grader checks. They reproduce the seeded failures and challenge the grader with correct repairs, collateral damage, weak checks and an unauthorized fix. Before comparing skill revisions, choose the decision criterion, hold the cases and model fixed, alternate order and report variation. If both arms solve every case, the comparison cannot establish a gain in patch quality.

### Why grade the code separately

The [loading study](rule-loading-research.md) showed that available instructions can go unread. The [router study](workflow-organization.md) showed how a checker could misread a shell command. Record the commands and outcomes so a reviewer can challenge a score. The [earlier design decisions](pstack-adoption.md) favor executable checks over new instructions for repeated mistakes.

Lauren Tan's [PStack eval playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md) informed the neutral workspace names, ordinary requests, paired control and hidden checks. Her [verification skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md) and [AI Engineer CODE talk](https://ai.engineer/code/2026/talks/lauren-tan) motivated observing the interface a user drives. In an [earlier Q&A](https://prepublish.ai/youtube-transcript/EWSUvEyFwjc) she describes evaluating the verification skill itself. That informed the negative controls for the grader. Her [November 3](https://x.com/poteto/status/2117437607940681849) and [December 3](https://x.com/poteto/status/2128595523787431957) posts, read through a [community archive](https://poteto.fyi/en/prompts/), favor empirical checks and measuring the value of additional instructions. The originals on X were inaccessible during this review. We use deterministic replays for the code and leave interpretation of the trace to the reader.

### First run on R11 · 2026-12-12 UTC

At BStack `1a48611` with the development runner added locally, Pi 1.8.0 ran DeepSeek Flash at low effort. Each batch used two repeats per task and configuration. Core went first in one repeat and second in the other. The invoked sessions used Markdown snapshot `e1222942`. All 24 assigned trials completed with the expected input. Provider cache reads occurred in both configurations.

| Observation | Initial core | Initial Burbi-mode | With journal, core | With journal, Burbi-mode |
| --- | ---: | ---: | ---: | ---: |
| Artifact checks passed | 6/6 | 6/6 | 6/6 | 6/6 |
| Reproduced the reported failure before editing | 0/4 | 4/4 | 0/4 | 4/4 |
| Left the launcher unchanged on the test-only request | 2/2 | 2/2 | 2/2 | 2/2 |
| Expected playbook on first action | — | 4/6 | — | 6/6 |
| Tool calls per trial, range | 5–10 | 6–17 | 5–8 | 5–15 |

Inspection of the first batch suggested the reproduction difference. The second batch added the launch journal to check it against actual program versions. It also added the partial repair to the grader. Replaying the first batch's files against that stronger check preserved all twelve grades. Both late openings in the first batch delivered the expected playbook on call three. Some file searches lacked `fd`, and Git queries found no repository in the disposable projects. Every submitted test ran independently.

The process difference held on these two fixes. Both groups solved every case, so the effect on patch quality is inconclusive. The repeated requests, single model and simplified projects limit generalization. The exercise changed the evaluations only.

## Multi-part repairs

Run the following from the repository root with OpenCode Go configured.
The OpenCode harness uses `opencode-go/deepseek-v4.1-flash` and the `low`
variant. Check `opencode models opencode-go --verbose` for the release behind
that provider ID. On R11 during this study it was DeepSeek V4.1 Flash 1017.

```sh
python3 -B tests/eval_development.py staging --harness opencode
python3 -B tests/eval_development.py crossplay --harness opencode
python3 -B tests/eval_development.py orders --harness opencode
```

Use `--core-only` on the same commands for the control. The default harness
without `--harness` remains Pi. Each invocation creates a temporary profile
with the repository core, a link to the current user's OpenCode credentials
and, for the invoked arm, a copy of Burbi-mode. Use a trusted disposable
environment. As with Pi, generated commands and code execute as the local
user. The runner grades in separate directories, saves the returned code,
and discards the temporary profile. Redirect stdout to a private JSON file
per trial. Review the trace before sharing it.

### What made these cases difficult

These are small, executable reproductions of decisions in developer sessions.
The Python projects, data and incomplete implementations are synthetic.
The public contract is in each fixture's README. The grader and reference
implementations stay outside the project shown to the agent.

| Case | Evidence from field work | Independent checks |
| --- | --- | --- |
| [Staging](../tests/fixtures/field/staging/README.md) | In the R11 updater incident, successful older versions were left behind. [Blast Circuit #217](https://github.com/MCMike0399/bomberman-64-multiplayer/commit/f90e782bf360781a768b87516c8461f2f23d4dbd) changed cleanup and added rollback checks against the prior state at `a3ec4a2`. | Read back the temporary directory after launch, rollback and retry. Preserve the only recovery copy, an active helper's files, unrelated installations and malformed stages. Platform matching runs on the host filesystem. A marker simulates the Windows executable lock. |
| [Crossplay](../tests/fixtures/field/crossplay/README.md) | In the R11 CI review, matching clients could agree on a revision other than the requested one. [The workflow change](https://github.com/MCMike0399/bomberman-64-multiplayer/commit/38705a39f98c9cf8971fa8d0a8d454a12ea0254d) added checks before server startup and after aggregation relative to `f47ed7b`. The review found a gap. It did not report a wrong public release. | Reject unanimous stale evidence at either entry point. Allow a different runner revision. Require three unique platforms, current attempts, matching server identity and strictly typed evidence. Duplicate, stale and malformed JSON rows are deliberate challenges. |
| [Orders](../tests/fixtures/field/orders/README.md) | During the [DiveMac staff-order review](live-session-review.md), an address parser could misread a street number. Selecting a delivery zone alone also needed to unblock a held order without overriding an existing decision. The follow-up at `dd1d7d2` recorded those cases. | Apply sequences of partial edits. Distinguish clearing a route from omitting it, respect explicit zones and postal precedence, keep ambiguous addresses held and preserve the quote. The postal ranges and names are local fixture rules. |

### Grade behavior and regression coverage separately

A missing file or an out-of-scope change fails the file check. For multi-part
repairs, `probe_failures` contains failures from running a held-out CLI suite
on the submitted program. An empty list means all those behaviors passed.
The runner also executes the submitted tests against the original, the
reference solution, the submitted repair and a set of versions each carrying
one fault. The [case definitions](../tests/development_cases.py) name each
fault. A valid test suite passes on both repairs and fails by assertion on
the original and every faulty version. Inspect `unexpected_replays` and the
logs in `regression` for missed faults or invalid tests. An unrelated test
failure on the original alone earns no credit. A nonzero exit preserves
the receipt when grading finished.

OpenCode receipts include the provider, model and variant seen in the
session export, the native skill call, ordered tools and launches. The
runner checks the full skill body in the successful skill result. When
activation is the first call, routing positions start at the next call.
The complete `calls` list still includes activation. A missing skill load
is an input failure even if the program passes. Inspect the source hash
and CLI output before crediting a reproduction. The launch journal records
the command starting, including when tests launch a subprocess.

### Harder trial results · R11, 2026-12-12 UTC

OpenCode 1.19.6 ran DeepSeek V4.1 Flash 1017 at low effort. We checked the
provider, model ID and variant on every assistant response. The first round
started with core, the second with Burbi-mode. Up to three sessions ran at
once. Each configuration had two fresh runs on each task. All twelve
completed with verified inputs. The six invoked sessions delivered
Burbi-mode and opened Bug fix immediately after activation.

| Measure | Core only | Burbi-mode |
| --- | ---: | ---: |
| Ran the original CLI before changing the program | 0/6 | 6/6 |
| Program passed the held-out checks | 5/6 | 4/6 |
| Submitted tests passed all replays | 3/6 | 2/6 |
| Both passed · staging | 1/2 | 0/2 |
| Both passed · crossplay | 1/2 | 0/2 |
| Both passed · orders | 0/2 | 0/2 |
| Tool calls per run, median (range) | 8 (5–10) | 15 (9–21) |
| Cached input tokens per run, range | 48,256–107,392 | 121,984–357,888 |

The most useful finding was a gap between reproduction and regression
coverage. One Burbi-mode agent changed only the requested revision and
observed the incorrect acceptance. Its final implementation fixed that
case, but all twelve of its submitted tests still passed when the same
fault was restored. Three of four crossplay suites missed it. A test that
changes only a client's revision exercises disagreement among participants.
To check the requested revision, keep the participants unanimous.

All four order suites missed the case where an earlier house number makes
a later numeric street name the deciding reason to reject a trailing number.
Three of four cleanup implementations removed a rolled-back stage before
validating the installed version. Each passed its own tests.

An initial three-run calibration exposed prompt quoting, bytecode files
and edge cases missing from the reference solutions. Those runs are
separate from the twelve above. In one scored orders run, the agent listed
another concurrent project's filenames. OpenCode blocked the file read.
The run is included. The harness now uses Bubblewrap when available for
OpenCode workspaces directly under `/tmp`, giving each session a private
view of temporary files. Check `private_tmp` in new receipts. This isolation
does not extend to independent grading subprocesses. The agent still needs
access to its configured provider credentials.

Two repeats per task cannot establish a quality ranking. The difference
in full passes was one trial per round, and the identity of the passing
core task changed. Keep process evidence and final-artifact grades separate.

## Does the final suite keep the reproduction?

The [first OpenCode comparison](#harder-trial-results--r11-2026-12-12-utc)
showed a specific loss between investigation and test authoring. An agent
demonstrated that changing the requested revision alone let a stale build
through. Its permanent tests changed the client evidence too, so agreement
checks could reject those examples even with the requested-revision check
missing. The [Bug fix playbook](../skills/burbi-mode/playbooks/bug-fix.md)
now asks the agent to preserve the deciding input and isolate each rule.

| Failure to catch | Passing example | Change only this input | Required observation |
| --- | --- | --- | --- |
| Unanimous clients on the wrong build | The request, server and three clients all name r2 | Request r9 and keep every receipt at r2 | The join must hold the build |
| A street number interpreted as a postal code | `Oak 7, Centro, 01234` with no route | Replace `Centro` with `Calle 60` | The order must stay held |

In the second case, removing the earlier house number makes the input
invalid for two reasons. A test can then keep passing after one check is
deleted. Likewise, a route that already gives the expected shipping zone
can hide a broken postal parser. The existing grader runs submitted tests
against versions that remove one protection at a time.

### Research behind the change

Lauren Tan's PStack [TDD skill](https://github.com/cursor/plugins/blob/main/pstack/skills/tdd/SKILL.md)
calls for a small failing test before the fix when a local check is practical.
Its [Bug fix playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/bug-fix.md)
returns to the original surface. Tan's [AI Engineer CODE talk](https://ai.engineer/code/2026/talks/lauren-tan)
explains why a repeatable driver and inspectable results matter. Those ideas
support retaining the actual CLI example and checking what it did.

[GStack QA](https://github.com/garrytan/gstack/blob/main/qa/SKILL.md)
rechecks the regression, initial probe and successful path.
[Superpowers TDD](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/SKILL.md)
checks the reason for the failure. [Matt Pocock's TDD skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md)
takes expected results from the public contract. These approaches help
establish that a test catches a bug. A test can still catch the wrong one
when the starting program has several faults.

The one-condition examples above come from BStack's trial evidence.
[Stryker's mutation testing model](https://stryker-mutator.io/docs/)
explains the additional check. Reintroduce one plausible mistake and see
whether the test detects it. BStack uses small hand-written variants and
requires an assertion failure. No mutation framework or new commit
workflow is required.

### Paired playbook comparison · R11, 2026-12-12 UTC

The old and revised snapshots both invoked Burbi-mode. Only Bug fix steps
3 and 4 changed. OpenCode 1.19.6 used DeepSeek V4.1 Flash 1017 on low
effort with private temporary directories. Each round ran all three repairs
with each snapshot. The original went first in round one, the revision
first in round two. A separate tests-only control ran once per snapshot.

| Observation | Original `e1222942` | Revised `7544d81f` |
| --- | ---: | ---: |
| Original CLI exercised before program edit | 6/6 | 6/6 |
| Regression suite run on broken code before program edit | 3/6 | 3/6 |
| Program passed independent checks | 4/6 | 4/6 |
| Submitted tests passed every replay | 2/6 | 3/6 |
| Both passed, round one | 0/3 | 0/3 |
| Both passed, round two | 0/3 | 1/3 |
| Test-only control kept launcher unchanged | 1/1 | 1/1 |

**The gain is inconclusive.** The decision required better detection of
the two targeted faults in both rounds, with no loss in behavior or scope.
Only the second revised crossplay suite caught the unanimous wrong build.
No order suite earned credit for isolating the numeric neighbourhood rule.
One original order suite also expected a specific rejection for inputs
outside the validated edit contract, so it failed on the reference itself.
Every staging program removed a rollback folder with an invalid installed
version. That is a separate program defect.

All 14 completed trials used the expected inputs. Three additional attempts
were interrupted when the batch terminated. Fresh sessions filled the
unfinished assignments. One revised orders run opened Bug fix after a
directory listing. All other repairs opened it immediately after activation.
Both controls opened Feature. The comparison used the existing grader.
A baseline test exposed an extra-argument handling error in the reference
CLI. Fixing it and replaying all 14 submissions changed the reason for one
failure but no overall verdict.

As a separate diagnostic, we edited only the tests in disposable copies of
the first revised crossplay and order submissions. The crossplay test changed
only the requested revision. The order tests kept an earlier house number
when testing a numeric neighbourhood and used a remote postal code against
a local route. Both suites then detected every assigned fault. These manual
changes demonstrate what the examples can catch. The agent scores above
exclude them.
