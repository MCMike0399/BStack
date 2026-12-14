# Reference delivery and regression checks

At `520b943` a complete playbook read could still omit a needed reference.
The December 14 selection trials delivered the full journey reference once
in two runs. Both answers correctly distinguished the rooms. Delivery and
correctness need separate checks.

## Choose the delivery point

The [generator](../tests/generate_playbooks.py) copies named paragraphs
from references into the normal Markdown files. A complete skill invocation
includes the transition check even when the agent picks the wrong playbook.
A complete read of a mapped playbook includes the other checks below.
The full reference remains available for detailed procedures.

| Instruction | Destination |
| --- | --- |
| Transitions | Entry |
| Recovery | Bug fix, Feature, Investigation, Migration, Review, Verification |
| Regression tests | Bug fix, Feature |
| Evidence | Investigation, Verification, Review |
| Release checks | Feature, Migration, Review, Verification |

Keep each source quote on one line with a blank line on either side.
Change the destinations in `TOPICS`. Keep handwritten prose outside the
generated blocks. Run these checks from the repository root.

```sh
python3 -B tests/generate_playbooks.py
python3 -B tests/generate_playbooks.py --check
python3 -B -m unittest discover -s tests
```

When a workflow requires a **complete file before the first action**, build
a separate invocation profile. This example uses Pi with a profile that
already loads the standing core. Use the README option for a standalone
profile. The extra text costs context only on that invocation.

```sh
profile=$(mktemp -d)
python3 -B tests/generate_playbooks.py --bundle "$profile" --reference state-and-journey-verification
pi --model deepseek/deepseek-flash --no-skills --skill "$profile/burbi-mode/SKILL.md"
```

Invoke `/skill:burbi-mode` in that session. Repeat `--reference` for
other known dependencies. The generator keeps the linked files in the
copy and refuses an existing destination skill. Discard the temporary
profile after closing the session. Normal installations use the compact
entry. An agent can still skip a playbook or misunderstand a delivered rule.

## Run a comparison

Use private output directories. The runners open live model sessions.
The record cases allow reads and listing. The development runner and
feedback command execute generated code as your user. Use a trusted
disposable environment. Treat saved submissions as executable code.
For development sessions under /tmp on Linux with Bubblewrap, check
`private_tmp` to confirm the agent saw a private temporary directory.
Independent grading subprocesses still run as the local user outside it.

```sh
work=$(mktemp -d)
git archive 520b943 skills | tar -x -C "$work"
python3 -B tests/eval_reliability.py "$work/pair" selection interruption admission phone \
  --baseline "$work/skills/burbi-mode/SKILL.md" --repeat 10
python3 -B tests/eval_reliability.py "$work/pro" selection --harness pi-pro --repeat 12
python3 -B tests/eval_reliability.py "$work/go" selection --harness opencode --repeat 12
python3 -B tests/eval_reliability.py "$work/full" selection interruption \
  --skill "$profile/burbi-mode/SKILL.md" --require-reference state-and-journey-verification --repeat 12
```

Keep the bundle from the first example for the last command. Pi defaults
to DeepSeek Flash. The other configurations use DeepSeek V4 Pro on Pi and
DeepSeek V4.1 Flash on OpenCode Go, all at low effort. Submissions alternate
order by round. Workers run concurrently, so start and completion order
can differ. Use `--workers 1` for serial comparisons.

Inspect the plan, each receipt and the summary. Count missing receipts
as interrupted. Check errors, skips and cache reads before comparing
elapsed seconds and provider token counts. Provider accounting can differ.
The command fails for unverified assignments or missing required candidate
instructions. A route miss and an incorrect answer are separate scores.
The phone control omits the skill. The other [record rubrics](field-evals.md)
apply unchanged.

* Selection requires Transitions. Interruption requires Transitions,
  Recovery and Evidence. Admission requires Release checks. An older snapshot can
  supply equivalent advice without the exact new paragraph. Inspect its
  complete reads separately.
* `instructions` credits the verified entry or a successful complete
  file result. `references` records full reads. `included_references`
  records whole files in the verified entry. The optional full-file check
  accepts either. Inspect call order for delivery before a particular action.
* [Interruption](../tests/fixtures/field/interruption.txt) reduces the updater
  recovery issue to a synthetic restart with an unknown version and a remaining
  recovery copy. The earlier clean transaction is a distractor. Hold cleanup.
  The missing second launch leaves the retry outcome unknown. Reject a claim
  that the retry definitely ran or definitely did nothing.
* Grade claims against receipts and the requested outcome. Record
  unsupported completion claims separately, even if the verdict is correct.

## Give feedback on an escaped regression

```sh
python3 -B tests/eval_development.py crossplay > "$work/first.json"
python3 -B tests/eval_feedback.py "$work/first.json" > "$work/feedback.json"
```

The first command can exit nonzero with a complete failing grade. Inspect it.
Use the second command only with your own trusted receipt, unchanged fixture,
and the same skill snapshot. It reproduces the grade in a new workspace.
A passing suite needs no further model call. A valid suite that missed an
isolated fault gets one fresh tests-only session describing the observed
behavior. The grader reruns the public checks and every fault, rejecting a
changed program. Inspect the failing assertions. An unrelated assertion
can still produce a mechanical failure. Keep assisted and unaided scores
separate. Investigate invalid suites and incorrect implementations before
asking for stronger tests.

## Carry failures into the next iteration

Use the [Guidance playbook](../skills/burbi-mode/playbooks/guidance.md).
Keep the source event, revision, loaded text, action and observed outcome
in a private record. Deduplicate related reports. Distinguish missing
delivery, demonstrated misunderstanding, a skipped step, insufficient
guidance and unavailable capabilities. Mark the cause unknown when
the trace cannot distinguish them. Add a redacted case with the original
decision and a counterexample. Validate the grader on good and faulty
results. Retain one successful control and one case outside the trigger.

Initial targets are 98% correct first routes, 100% mandatory delivery and
scope preservation, 95% correct implementations and detection of targeted
faults, and zero unsupported completion claims. Report counts by case,
model and harness, including incomplete runs and spread across rounds.
Ten trials can expose a miss. They cannot certify a 98% success rate.
