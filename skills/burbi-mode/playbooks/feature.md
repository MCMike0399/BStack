# Feature

<!-- generated -->
> **Recovery.** For retries or interruptions, check the last durable effect before resuming. Watch for delayed or duplicate effects.

> **Regression tests.** For in-scope regressions, keep a replay. Where feasible, verify the intended failure on broken code and a pass on the fix. If practical, restore each fault separately in a disposable copy of the fix. Rerun unchanged. Count only the intended assertion failure. Strengthen weak tests within scope and recheck both versions. Report gaps.

> **Release checks.** Before each release stage, match its required verdicts to the candidate and target. Hold dependent stages when evidence is missing, stale or failing.
<!-- end -->

Open [Project verification](../references/project-verification.md) before planning checks that need a running app, device, or external dependency the usual checks do not exercise, and before choosing release checks. Before writing or updating a verification recipe, open [Verification recipes](../references/verification-recipes.md).

For a request to add tests, the behavior under test is the example. If a new test fails on current code, report the defect, leave the failing test in place, and keep the expected value from the requirement.

1. Describe who uses the new behavior, how they reach it, and an observable example that would satisfy the request. Identify the existing behavior and interfaces that the example still depends on.
2. Trace the affected path. Decide the shape of any data or state before changing its logic. For a plan-only or design-only request, finish by reporting the approach and its checks.
3. Build the smallest slice that yields a useful result through the real entry point. For dependent slices, verify each before building on it.
4. Run the acceptance example and the relevant existing checks. Exercise a consequential failure or recovery path when the change affects one. Report what works for the user, the evidence, and any gap.
