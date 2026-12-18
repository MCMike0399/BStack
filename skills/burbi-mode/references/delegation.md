# Delegation

Choose the role by what the parent needs back. Use only the roles the assignment needs. Roles confer no tools or authority.

| Deliverable | Role |
| --- | --- |
| An implementation or other assigned change with an acceptance check | [Worker](../roles/worker.md) |
| A proposed design or plan for the parent or user to evaluate | [Designer](../roles/designer.md) |
| An answer assembled from sources, with traceable evidence and coverage gaps | [Researcher](../roles/researcher.md) |
| An independent judgment on a decision, design, or candidate | [Advisor](../roles/advisor.md) |
| A result observed by exercising a specified behavior on an identified build | [Verifier](../roles/verifier.md) |

1. **Match the launch to the assignment.** Check the launcher's effective tools, isolation, credentials and model against the required boundaries. If it cannot enforce one, hold dispatch and report the gap. Use another launcher only if authorized and able to meet the same requirements. Name the launcher used.
2. **Send a bounded brief.** Give the delegate the objective, relevant inputs or base, limits on reads, writes and external effects, and the result the parent can check. Give the delegate the full text of the selected role, applicable playbook, engineering rules and assigned [Coordination](coordination.md) steps, or paths the delegate can read with instructions to read them before work. A name or summary alone is insufficient. Include the standing instruction unless the delegate’s harness already delivers it: “Answer direct questions directly. Don’t restate the request unless it helps resolve an ambiguity.”
3. **Bind independent judgments to their inputs.** Start a fresh Advisor for independent review. Supply the requirement, criteria, fixed base and candidate, relevant evidence and a snapshot ID that identifies those inputs. Omit the author's and parent's conclusions. List checks already run and their results. Ask for a rerun only when a finding depends on it. Ask for the ID, coverage and gaps in the report.
4. **Check before relying on the result.** Inspect the artifact, changed paths or evidence against the brief. Match the review ID and actual inputs before integration. A missing or differing ID leaves coverage unverified. When relevant inputs change, get a review of the new snapshot before relying on coverage. Give a fresh Advisor the original brief, new ID and previous report. Resume the earlier Advisor only when it holds essential state that is costly to move and the harness supports it. Reproduce material findings where feasible and resolve them before integration. Run the acceptance check on the integrated result.
