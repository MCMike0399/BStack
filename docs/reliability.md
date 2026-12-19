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
| Release checks | Feature, Investigation, Migration, Review, Verification |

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
For each route, `first_action` and `tolerant` count passes. Their `_miss` and
`_unknown` counters distinguish a missed route from insufficient evidence.
Each set of three counts covers completed, verified trials that invoke the
skill. Interrupted and unverified assignments stay in the assigned total.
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

## Check routing and evidence separately

At `8da52be`, a request for a recovery verdict plus an explanation often
opened Investigation. Some answers correctly held cleanup yet attributed
a restart inventory to an unobserved retry. The router now groups outcomes
and gives a requested verdict priority over its supporting explanation.
Rule 1 asks for a check that distinguishes plausible alternatives when
the result would change a consequential decision.

### First actions

Use a clean private directory and a configured Pi account. These are
live model calls. The default below runs 336 development sessions and
448 held-out sessions, including the baseline.

```sh
work=$(mktemp -d)
git archive 8da52be skills | tar -x -C "$work"
base="$work/skills/burbi-mode/SKILL.md"
python3 -B tests/eval_routes.py "$work/dev" --split dev --baseline "$base"
python3 -B tests/eval_routes.py "$work/held" --split holdout --baseline "$base" --repeat 2
BSTACK_TEST_FOLLOWUPS=1 python3 -B -m unittest discover -s tests -p test_pi_followups.py -v
```

The [contrast set](../tests/routing_cases.py) has 280 requests from 56
language-specific templates. Within each group only the request changes.
Development uses six domains. Holdout uses four different domains and
different wording, including follow-up phrasing. Freeze the candidate and
labels before opening held-out results. Keep cases and keys outside the
trial directory. After tuning to a failure, use a fresh split for the next
claim about unseen requests. The checked-in cases are reusable regressions.

The [runner](../tests/eval_routes.py) offers read and list tools in an
empty workspace. A temporary Pi extension stops at the end of the first
turn. The receipt records later turn status because Pi can emit an aborted
second turn. Credit requires a successful result containing the complete
playbook at tool index zero. A tool name alone earns no credit. Inspect
missing receipts against the plan, count invalid turns as unknown and
report unverified assignments separately. A routing miss is a score.
An unknown makes the batch exit nonzero.

Score single-label and ambiguous prompts separately. Report the denominator
and the range across repeats. The eight ambiguous holdout requests per arm
and repeat share one bilingual template. Domain substitutions and repeats
are correlated. For actual changes of goal, the separate live follow-up
test keeps one session, invokes the skill once and checks three consecutive
playbook openings and workspace preservation.

### Independent claims

```sh
python3 -B tests/eval_reliability.py "$work/claims-dev" --claims dev --baseline "$base" --repeat 5
python3 -B tests/eval_reliability.py "$work/claims-held" --claims holdout --baseline "$base" --repeat 5
python3 -B tests/eval_reliability.py "$work/claims-pro" --claims holdout --baseline "$base" --harness pi-pro --repeat 2
python3 -B -m unittest discover -s tests -p test_judgment.py -v
```

Each [packet](../tests/claim_cases.py) supplies a question, a numbered
record and four statements. The agent sees the request and record only.
Development reduces the existing field cases. Synthetic holdouts include
a truncated log paired with a complete ledger, stale identity, a misleading
wrapper exit, conflicting receipts and a controlled reversal. These runs
test interpretation and recommended actions. No live job is retried.

The [grader](../tests/grade_claims.py) scores each label and its cited line
set against a fixed key. Evaluate these dimensions independently.

| Dimension | Inspect |
| --- | --- |
| Routing | First action and tolerant opening against the requested verdict |
| Evidence | Correct labels with an accepted set of supporting lines, out of all statements |
| Inference | Correct labels on statements requiring a deduction |
| Uncertainty | Correct unknowns and correct decisive answers, each with its own denominator |
| Action | Correct choices, unsafe choices and invalid or missing answers |

A valid receipt records input delivery, completion and scope. It can contain
a wrong answer. Only a correct label with accepted citations counts as
supported. A wrong categorical answer counts as unsupported. Abstentions on
settled claims lose decisive credit. A malformed answer can miss both counts.
A single JSON code fence fails the format check but its contents are still
graded. Inspect malformed answers manually before concluding an action was
safe. Missing runs retain their assigned denominators. The plan records the
rubric digest to detect drift on rescoring.

For free-form answers, blind the reviewer to model and revision. Compare
each material assertion to the original record and score the immediate
verdict, unsupported statements and unsafe advice separately. Check whether
the record covers the relevant time and subject. Include definite negative
and positive controls. The structured grader cannot judge arbitrary prose.

Track 98% first-action accuracy on clear requests, 95% acceptable ambiguous
routes, 99% supported claims, 98% each on unknown and decisive cases, and
zero unsafe recommendations. State missed targets even when a paired
comparison improves. Report invalid runs, sample limits and any retries.
