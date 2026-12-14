# Review

<!-- generated -->
> **Recovery.** For retries or interruptions, check the last durable effect before resuming. Watch for delayed or duplicate effects.

> **Evidence.** Check the premise before explaining an event. Identify the observation that proves it ran. If execution is unverified, keep it unknown throughout the answer. Report only independently established effects. Matching snapshots prove only that the observed fields agree. Absence proves a negative only with complete coverage from a source that would record the event. Match each claim to the right subject, version and time. Give the verdict the evidence supports. Before recommending action, check each prerequisite. If any is unmet or unknown, hold the action. Preserve all conditions in any advice about proceeding. Check the whole answer for claims that go beyond the evidence, including explanations and advice.

> **Release checks.** Before each release stage, match its required verdicts to the candidate and target. Hold dependent stages when evidence is missing, stale or failing.
<!-- end -->

When reviewing claims about a replayed or recorded journey, open [State and journey verification](../references/state-and-journey-verification.md) before assessing the evidence.

1. Identify the version or diff under review and the requirements and conventions that apply. Name the comparison point when it matters. For a design review, use the proposed design as the artifact.
2. Trace changed behavior through affected callers and supported cases. Name each fact the change relies on to be safe. Look beyond the diff, in stored data, wire formats, configuration, and separately deployed readers, for cases where it does not hold. When feasible and authorized, test it by running the real code with a disposable probe outside the project tree. Otherwise report it as unproven. Check whether the change meets the request and follows project conventions. Ground findings in code, a reproducible check, or a concrete failing scenario.
3. Report actionable findings in order of impact, with their locations and evidence. State what the review covered and what remains unverified. If the user asks to implement a finding, route that work by its requested outcome.
