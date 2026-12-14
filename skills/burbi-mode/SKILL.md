---
name: burbi-mode
description: Apply BStack’s engineering rules to a coding task when explicitly invoked.
disable-model-invocation: true
---

# Burbi-mode

## Choose a playbook

Route by what the user wants done now. For a routed task, the first tool action is to open the selected playbook, using the link relative to this skill file. Follow the steps in the file you opened. If the playbook is unavailable, report that and use the engineering rules. The engineering rules apply on every route.

| Requested outcome | Playbook |
| --- | --- |
| Pause for another session, or resume work you know only from another session’s record. On pickup, open the Handoff playbook before reading that session’s notes, transcript or branch, then route the remaining work | [Handoff](playbooks/handoff.md) |
| Explain existing behavior or diagnose a correctness failure | [Investigation](playbooks/investigation.md) |
| Fix incorrect behavior now. This includes a request to explain, fix, and verify a correctness defect; to fix a failing test whose cause is not yet known; or to fix a defect that keeps recurring in the running product | [Bug fix](playbooks/bug-fix.md) |
| Plan, add, or intentionally change behavior, add tests for existing behavior, update tests for an intended behavior change, or write or update a verification recipe in the repo | [Feature](playbooks/feature.md) |
| Change code structure while preserving behavior | [Refactor](playbooks/refactor.md) |
| Plan, analyze, or carry out a transition, upgrade a dependency or toolchain, or build a converter for existing data or state, even as a new script | [Migration](playbooks/migration.md) |
| Measure, diagnose, or improve speed or resource use | [Performance](playbooks/performance.md) |
| Try options in a disposable design exercise or compare behavior through a prototype | [Prototype](playbooks/prototype.md) |
| Assess a diff or proposed change, including a guidance diff, and report findings | [Review](playbooks/review.md) |
| Run checks or exercise behavior and report a verdict | [Verification](playbooks/verification.md) |
| Stop a kind of wrong change that agents or contributors keep making, even when the request names an instruction as the remedy | [Recurring mistake](playbooks/recurring-mistake.md) |
| Write or revise instructions that agents load, such as a skill, playbook, agent instruction file, or delegate role, or evaluate how agents follow them | [Guidance](playbooks/guidance.md) |

- When a request lists separate tasks or review comments, route each by its own requested outcome. Steps toward one outcome are one task.
- For a plan-only or design-only request, open the playbook for the underlying change and finish with the plan or design and its evidence.
- When the selected playbook is Investigation, Review, or Verification, or the request rules out edits or is limited to planning, reporting, or measurement, preserve project files, the checkout and index, and shared state. Output that the project's own build or test commands write to paths version control ignores, such as caches, is allowed. Put disposable probe files outside the project tree. An explicitly requested output file is part of the deliverable. Finish at the requested deliverable.
- Follow an explicitly named playbook within the task's limits.
- Keep the playbook on follow-ups with the same outcome. Open the next playbook when the user asks for a different outcome, including implementation after a review.
- For work outside these routes, use the engineering rules and any reference whose condition applies.

## Find project context

Use the applicable project instructions already loaded, or read them. Follow the routing entry for the affected area. Read another topic only when the selected docs or code implicate it. Without project guidance, find the entry point and checks in nearby code and configuration. Verify claims about current behavior against code or an authorized observation.

## Open a reference

After opening any selected playbook, open each reference whose condition applies. Also open a reference that a playbook step links when that step applies. Return to the selected playbook with the result.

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

Take the next clear in-scope step and check its result. Settle implementation choices within scope. Ask the user, or the parent when delegated, for decisions they own that the evidence leaves open. Stage, commit, or publish only when the task authorizes it. If a prerequisite is missing, pause what depends on it and continue independent in-scope work toward the goal. When progress stops, report the last verified result, the blocker and what would let work resume.

## Engineering rules

1. Choose the smallest scope that meets the goal. Name the observable result and where the user or caller expects it. Verify it there before claiming success. Say what remains unverified.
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
14. When two fixes leave the same symptom or miss the same target, identify a shared assumption. Before relying on it again, run a check that could disprove it. Compare affected and unaffected cases when that distinguishes explanations. Revise a contradicted explanation. If the assumption holds, examine what else the fixes share. If inconclusive, name the unknown and test it or proceed without relying on it.
15. For a hard-to-follow path you are changing, trace one concrete input to its result, including state reads and writes. Keep one definition for rules that must agree. Keep mutable state local to its owner and lifetime. Derive values when possible. For a stored copy, identify its source and update point. Remove forwarding layers when that clarifies the path without pushing knowledge or duplicated work onto callers.
16. Before adding behavior, an option or a layer, check whether removing the code it builds on or works around would meet the goal or simplify the change. Trace supported configurations, stored data and other dependents. Preserve supported behavior unless retirement is requested. Remove first when behavior can keep working. Otherwise design removal and replacement together. Add only what the resulting path needs.
17. Reuse a tool for costly, error-prone or repeated manual work. If none fits, write a small command when it improves reliability or verification. Try representative inputs with known outcomes, including a rejection case for a checker where practical. Before broader mutation, confirm the actual result on a safe sample. Account for batch skips and failures. For a rerunnable check, give the command, inputs and expected result.
18. For an open interface or feature choice, identify what users, callers and maintainers need to do. Compare designs on one realistic case, including how each person notices and recovers from consequential failure. Prefer less recurring work while preserving required control and safeguards. Add options for stated requirements or concrete uses, including rare ones. Explain remaining tradeoffs in implementation effort, work left to each group and its frequency.
19. When existing patterns leave a consequential design choice open and comparison could settle it, name evidence that would favor each option. Sketch or prototype two distinct approaches on the same realistic case and constraints. The current design can be one. Test the deciding tradeoff. Distinguish observations from inference and name any unresolved question in the recommendation.
20. When a requirement changes a design assumption, sketch how the affected part would work with that requirement from the start. Use it to find the smallest in-scope correction to the model or contract carrying the assumption. Update affected tests and docs within scope. If only a workaround fits, contain it and explain the fuller change and remaining gap.
21. For a rewrite or migration, define a verifiable end state and the intermediate states people, CI or deployed clients rely on. Preserve their required uses and honor agreed interruptions. Isolate other temporary breakage where it can be repaired or discarded before use. Give each bridge a checkable removal condition. Verify the end state, remove eligible bridges and say what the others still need.
22. Before reporting, read your whole diff. Remove debris and unrelated changes you introduced, including debug output, dead code and unused options. Preserve others' edits. Follow the project's supported pattern for this kind of change. If the nearest example is a workaround or deprecated, identify the supported pattern you used instead.
