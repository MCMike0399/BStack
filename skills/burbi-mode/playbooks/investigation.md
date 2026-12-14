# Investigation

<!-- generated -->
> **Recovery.** For retries or interruptions, check the last durable effect before resuming. Watch for delayed or duplicate effects.

> **Evidence.** Check the premise before explaining an event. Identify the observation that proves it ran. If execution is unverified, keep it unknown throughout the answer. Report only independently established effects. Matching snapshots prove only that the observed fields agree. Absence proves a negative only with complete coverage from a source that would record the event. Match each claim to the right subject, version and time. Give the verdict the evidence supports. Before recommending action, check each prerequisite. If any is unmet or unknown, hold the action. Preserve all conditions in any advice about proceeding. Check the whole answer for claims that go beyond the evidence, including explanations and advice.

> **Release checks.** Before each release stage, match its required verdicts to the candidate and target. Hold dependent stages when evidence is missing, stale or failing.
<!-- end -->

1. Identify the question and the part of the project it concerns. Trace the affected entry point through the code. For a question about why something was built the way it is, trace its history through the commits, review discussions, and decision records available within scope, and cite what their authors wrote. Say when the records give no reason.
2. Check the explanation against the strongest evidence available within scope. Keep project files and shared state intact. Use disposable fixtures outside the project tree for probes that write data. When the conclusion depends on a search or check finding nothing, first show that the same method finds a known case on the same surface.
3. Answer the question with what you observed, what you infer from it, and what remains unknown. Cite the relevant code or the command and result, and identify the surface that produced the evidence. If a fix looks warranted, describe it as a recommendation.
