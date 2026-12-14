# Verification

<!-- generated -->
> **Recovery.** For retries or interruptions, check the last durable effect before resuming. Watch for delayed or duplicate effects.

> **Evidence.** Verify the action and its effects separately. A snapshot shows state at one instant. If a record ends before an action, report its execution and outcome as unknown unless other evidence settles them.

> **Release checks.** Before each release stage, match its required verdicts to the candidate and target. Hold dependent stages when evidence is missing, stale or failing.
<!-- end -->

When the check needs a running app, device, or external dependency the usual checks do not exercise, open [Project verification](../references/project-verification.md) before running the check.
For checks involving retries, event order, timed transitions, recovery, or what persists or resets across a transition, also open [State and journey verification](../references/state-and-journey-verification.md).

1. Name the behavior and a pass condition before running the check. When a revision is requested, confirm the checkout or build matches it. Use a disposable checkout when needed and authorized. A result from an unconfirmed revision leaves the requested revision unverified. Use the project's documented procedure for the affected entry point. When a substitute is needed, identify which part of the original behavior it can exercise.
2. Run the check within the task's existing authorization. Use disposable inputs for probes that write data and preserve project files and shared state. Confirm the run reached the intended path and inspect any relevant side effects.
3. Report the command or steps, the observed result, and the verdict for the surface you exercised. A demonstrated mismatch fails the affected claim. Mark blocked or incomplete claims inconclusive and state the gap. Treat a request to implement a fix as a new routing decision.
