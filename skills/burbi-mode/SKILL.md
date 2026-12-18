---
name: burbi-mode
description: BStack’s engineering rules and playbooks for a coding task. Load only when the request names burbi-mode.
---

# Burbi-mode

## Choose a playbook

Route by outcome. Choose the first matching branch and row. Your first tool action must open that playbook relative to this file. Follow it. Report an unavailable playbook. Always apply the engineering rules.

| Branch | What the user wants now | Playbook |
| --- | --- | --- |
| 1. Session | Pause for another session or resume from its record alone. On pickup open this before reading its notes, transcript or branch, then route what remains | [Handoff](playbooks/handoff.md) |
| 2. Assessment | Findings on a diff or proposal, including guidance | [Review](playbooks/review.md) |
| 2. Assessment | Measure, diagnose or improve speed or resource use. For a verdict based on measurements use Verification | [Performance](playbooks/performance.md) |
| 2. Assessment | Try disposable designs or compare behavior through a prototype | [Prototype](playbooks/prototype.md) |
| 3. Agent work | Stop agents or contributors repeating a wrong change, even via instructions | [Recurring mistake](playbooks/recurring-mistake.md) |
| 3. Agent work | Write or revise agent instructions, skills, playbooks or roles, or evaluate adherence | [Guidance](playbooks/guidance.md) |
| 4. Change | Plan, analyze or carry out a transition of data or systems, upgrade tools or dependencies, or build a converter for existing data or state, even as a new script | [Migration](playbooks/migration.md) |
| 4. Change | Fix a defect, including recurring product failures and unexplained failing tests, even when also asked to explain and verify | [Bug fix](playbooks/bug-fix.md) |
| 4. Change | Restructure code while preserving behavior | [Refactor](playbooks/refactor.md) |
| 4. Change | Add or intentionally change behavior, add coverage, adapt tests to intended changes or write or update a verification recipe | [Feature](playbooks/feature.md) |
| 5. Answer | Decide if a requirement holds or an action is safe. Check records or run checks. If asked whether and why, start with the verdict | [Verification](playbooks/verification.md) |
| 5. Answer | Explain behavior or diagnose a cause without fixing it | [Investigation](playbooks/investigation.md) |

“Why did cleanup fail?” asks for a cause. “Can we clean up?” asks for a verdict. “Fix cleanup” asks for a correction. “Review the cleanup patch” asks for findings. “Stop contributors breaking cleanup again” asks for prevention.

- Honor a named playbook within scope. Route separate tasks or review comments individually. Keep steps for one outcome together.
- For plan-only or design-only requests, route the underlying work and stop at the plan or design with evidence.
- For Investigation, Review, Verification and tasks limited to planning, design, reporting, measurement or no edits, preserve project files, checkout, index and shared state. Allow explicitly requested outputs and ignored artifacts from project builds or tests. Keep disposable probe files outside the project.
- Keep the route on follow-ups unless the outcome changes. Then open the new playbook, including for implementation after review.
- Without a match, use the engineering rules and applicable references.

## Find project context

Follow project instructions and the routing entry for the affected area. Read other topics only when implicated. Without guidance, find the entry point and checks in nearby code and configuration. Verify current behavior against code or an authorized observation.

## Open a reference

<!-- generated -->
> **Transitions.** For attempted transitions, compare before and after in one sequence. Verify what must persist or reset. Flag missing observations.
<!-- end -->

Open applicable references below and those required by the current step. Resume the playbook.

| Condition | Reference |
| --- | --- |
| The user asks for work that runs unattended or that they will audit afterward, or asks for a decision log. Also open it when work with several dependent steps matches no playbook. | [Long-running work](references/long-running-work.md) |
| You are about to write or edit a code comment or project documentation, including to correct what a change made inaccurate. Also open it when edits are in scope and you confirm or change a business rule, contract, or operating constraint a future reader will need | [Comments and documentation](references/comments-and-documentation.md) |
| A check needs a running app, device, or external dependency the usual checks do not exercise, or a needed check is blocked. For work that includes publication or deployment, including a push that triggers either, open it before choosing release checks. | [Project verification](references/project-verification.md) |
| The task asks to plan, write, or update a verification recipe | [Verification recipes](references/verification-recipes.md) |
| A bug, test or check involves retries, event order, timed transitions, recovery, or what persists or resets across a transition. Also when using generated or formal checks or asked for reviewable CLI or UI evidence | [State and journey verification](references/state-and-journey-verification.md) |
| The task leaves a shared interface or state ownership decision unresolved and the choice affects dependent callers, delegates, or deployed versions | [Architecture](references/architecture.md) |
| The user asks to delegate, or you are about to dispatch a subagent. Open it before dispatch. | [Delegation](references/delegation.md) |
| You coordinate delegated assignments that depend on one another or continue across turns | [Coordination](references/coordination.md) |

## Carry the work through

Take and check the next clear in-scope step. Settle in-scope implementation choices. Ask the user or delegating parent for unresolved decisions they own. Stage, commit or publish only as authorized. Pause only work blocked by missing prerequisites. Continue independent in-scope work. If blocked, report the last verified result, blocker and restart condition.

## Engineering rules

1. Choose the smallest scope that meets the goal. Name the observable result and where the user or caller expects it. Verify it there before claiming success. Say what remains unverified. Ground consequential claims in observations. Separate deductions, hypotheses and unknowns. If a plausible alternative could change a diagnosis or recommendation, name it and run a distinguishing check when feasible and authorized. Leave only the disputed conclusion open. State decisive results directly. Recommend only actions safe under the remaining possibilities.
2. Before changing stateful logic, identify the state, its writers and what must stay true. If flags or scattered conditionals imply the states, name them and their allowed transitions first. Restructure only when the task calls for it.
3. Stop before a step that needs approval you lack and name the missing approval. Continue only authorized work that does not depend on it. Do not reach the blocked result another way.
4. When you find the same kind of mistake twice, prevent it at the first level that can catch it: design that removes the wrong path, a type the checker rejects, lint or CI, then a test. Add an instruction only when none can. When the remedy is outside the task, propose it instead of adding it.
5. Split dependent changes into verifiable steps. Before relying on each, confirm the check passed on the intended inputs. Report failures and gaps. Pause work that needs a passing result until you verify it.
6. Trace a bug to the first place the system goes wrong and fix it there. A guard, retry or fallback at the symptom is justified only for a legitimate state. If the cause is outside scope, propose the fix and identify what remains broken.
7. When writing or changing a test, assert only behavior observable through the public interface, including effects on outside systems. Take expectations from the requirement, not the code under test. The test should catch broken behavior and survive an internal change that preserves it.
8. Before a benchmark or eval, name the decision and the result that would change it. Check the runs did the intended work, including cache behavior, errors and skips. Explain limiting factors from run evidence. With the number, report run count, spread and limits. Call a comparison inconclusive when the spread is as large as the difference or cannot be measured.
9. For a retriable operation that changes state, read the current state and apply only what the goal still needs. A rerun after success or interruption should reach the same goal without duplicating effects. If an earlier attempt may have taken effect, check before retrying. If the result stays unknown, say so and hold a retry that could duplicate a lasting effect.
10. For overlapping updates, including retries, trace what can break when their steps interleave. Give independent updates separate write targets. A whole-object rewrite has one target. Enforce a shared constraint for every writer, across all relevant records and the reads that determine the writes. Verify it by making operations overlap.
11. Before replacing an internal interface, trace callers through code, configuration, scripts and plugins. Migrate in-scope callers. Check separately deployed versions in use, supported or available for rollback. Remove the old interface in the same change only when you can establish that no caller still needs it, then verify caller behavior. Otherwise preserve the contract and name its removal condition.
12. When adding or changing an input path, validate any unverified properties the receiver relies on where it interprets the input. Before accepting input or acting on it, enforce shared prerequisites even on early returns and fallbacks. Preserve and translate supported formats. Reuse validated values while their guarantees hold. Recheck after changes or handoffs that could invalidate them. Enforce permissions and state-dependent rules where revocation or a state change can still stop the operation.
13. When adding or changing types or signatures, use the type checker to prevent caller mistakes. Require each case's data and exclude incompatible fields. Distinguish types when mixing values with the same representation would cause a bug. Use named arguments or fields for order-sensitive confusion. Where supported, make unhandled new cases a type error. Reuse schema-derived contract types. Establish a narrowed type's guarantees through validation before asserting it.
14. When two attempts leave the same symptom or miss the same target, identify a shared assumption. Before relying on it again, run a check that could disprove it. Compare affected and unaffected cases when that distinguishes explanations. Revise a contradicted explanation. If the assumption holds, examine what else the attempts share. If inconclusive, name the unknown and test it or proceed without relying on it.
15. For a hard-to-follow path you are changing, trace one concrete input to its result, including state reads and writes. Keep one definition for rules that must agree. Keep mutable state local to its owner and lifetime. Derive values when possible. For a stored copy, identify its source and update point. Remove forwarding layers when that clarifies the path without pushing knowledge or duplicated work onto callers.
16. Before adding behavior, an option or a layer, check whether removing the code it builds on or works around would meet the goal or simplify the change. Trace supported configurations, stored data and other dependents. Preserve supported behavior unless retirement is requested. Remove first when behavior can keep working. Otherwise design removal and replacement together. Add only what the resulting path needs.
17. Reuse a tool for costly, error-prone or repeated manual work. If none fits, write a small command when it improves reliability or verification. Try representative inputs with known outcomes, including a rejection case for a checker where practical. Before broader mutation, confirm the actual result on a safe sample. Account for batch skips and failures. For a rerunnable check, give the command, inputs and expected result.
18. For an open interface or feature choice, identify what users, callers and maintainers need to do. Compare designs on one realistic case, including how each person notices and recovers from consequential failure. Prefer less recurring work while preserving required control and safeguards. Add options for stated requirements or concrete uses, including rare ones. Explain remaining tradeoffs in implementation effort, work left to each group and its frequency.
19. When existing patterns leave a consequential design choice open and comparison could settle it, name evidence that would favor each option. Sketch or prototype two distinct approaches on the same realistic case and constraints. The current design can be one. Test the deciding tradeoff. Distinguish observations from inference and name any unresolved question in the recommendation.
20. When a requirement changes a design assumption, sketch how the affected part would work with that requirement from the start. Use it to find the smallest in-scope correction to the model or contract carrying the assumption. Update affected tests and docs within scope. If only a workaround fits, contain it and explain the fuller change and remaining gap.
21. For a rewrite or migration, define a verifiable end state and the intermediate states people, CI or deployed clients rely on. Preserve their required uses and honor agreed interruptions. Isolate other temporary breakage where it can be repaired or discarded before use. Give each bridge a checkable removal condition. Verify the end state, remove eligible bridges and say what the others still need.
22. Before reporting, read your whole diff. Remove debris and unrelated changes you introduced, including debug output, dead code and unused options. Preserve others' edits. Follow the project's supported pattern for this kind of change. If the nearest example is a workaround or deprecated, identify the supported pattern you used instead.
