# Field evaluations

These cases come from development sessions on December 6–8, 2026. The inputs are short, redacted records of the observations available at the decision. The Blast Circuit and ChopperBot cases also have executable checks in the original projects. Keep the answer criteria below outside the session under test.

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
