# Choosing a delegate by the evidence it returns

## December 2026 decision

Keep the one-line core for ordinary requests, the 22 inline rules on explicit invocation, and the existing playbook order. Give delegated work two additional contracts, Researcher and Verifier. The parent selects a role in the delegation reference. A single-agent task incurs no role-file reads. Keep design with the Worker who must deliver a design, advice with the Advisor who must challenge it, and coordination with the parent.

The owner asked to revisit the core and specifically valued “Answer direct questions directly.” The second sentence permits a restatement when it resolves ambiguity. In the owner T3 review, delegates given that wording returned merge judgments and design recommendations up front. Some also qualified what they could prove about a deployment. These are compatible observations. They cannot isolate the effect of fourteen words from the rest of the prompt. We kept the sentence and its exception. A child whose core delivery is known needs no duplicate copy. A child with unknown inheritance still receives it in the brief.

## Where the split matters

Consider a parent deciding whether a release fixed an intermittent failure. Reading release notes can establish what the authors claim and which builds they name. A review can identify a flaw in the proposed fix. Exercising the affected entry point can establish what happened on one identified build. In the field, agents received source-collection, design-challenge and check-running assignments even when the brief used the same role name. A desktop build succeeding also left device behavior open. These records motivated different return values and different limits on what the parent can infer.

| Parent's question | What the handoff must contain |
| --- | --- |
| What do the primary sources establish? | Researcher returns attributable claims, search coverage, and gaps or conflicts. |
| Should we accept this proposed change? | Advisor returns a judgment on fixed inputs, the consequence of each finding, and any limits. |
| Does the named build pass this check? | Verifier returns the exercised surface, expected and observed results, and a verdict tied to the build. |
| Who will make the change or draft the design? | Worker returns the artifact and acceptance evidence. |

An alternative was to keep two roles and specify all four deliverables anew in every brief. That works for one-off work. The recurring source and verification assignments justify a short contract the parent can point to. A permanent release manager or coordinator would add another handoff without a new required output in these cases. Roles confer no tools or publication authority. See the [earlier role pilot](subagents-research.md) and the [field coordination study](agent-team-workflow-research.md).

## External designs considered

- Lauren Tan's pstack gives the agent routes to evidence, including how to drive a feature and show what happened. Her AI Engineer CODE talk places runtime verification alongside enforceable architecture, static checks and tests. Her X article *Loops You Can Trust* treats the output of one stage as input to the next. Her pstack guide connects verification to knowing how to drive the product. These examples favor a verifiable handoff. The talk's throughput figures measure her team's work. [pstack source](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) · [AI Engineer talk](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) · [Loops You Can Trust](https://x.com/poteto/status/2069824386283319343) · [pstack guide](https://x.com/poteto/status/2094457600259842065)
- Theo Browne's tstack distinguishes a model council, a review loop and a PR watcher. They have different completion conditions. BStack borrows the distinction between a judgment and ownership of the next action. Model counts and hosting-specific release steps remain choices for the assignment. [tstack](https://github.com/t3dotgg/tstack/tree/1a1d7b076a633d31a33b2f3b984b7f9a9351246d)
- Matt Pocock's research skill asks for an answer traceable to primary sources. His code review separately tests the diff against standards and the originating specification. BStack's Researcher can deliver a cited answer without changing a repository when the user only asked a question. [Research](https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/research/SKILL.md) · [Code review](https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/code-review/SKILL.md)
- Garry Tan's gstack separates review, QA and shipping, and reports the settings and limitations of its planted-defect evaluations. An independent check can return a failure without taking on the fix or the release. Its evaluation numbers apply to its own configurations. [gstack](https://github.com/garrytan/gstack/tree/6b90865e40555a6ae106a2afdf9473b74b172e89)
- Anthropic's Research team found that poorly divided searches duplicate effort. They specify the objective, tools, boundaries and expected output when delegating. That supports dividing a history audit by disjoint sources and reconciling quotations before counting events. [Engineering report](https://www.anthropic.com/research/multi-agent-research-system)

## Context and verification

Every invoked task loads the entry file. The previous loading experiment found that moving full rules behind pointers could save upfront tokens while leaving the detailed rules unread. This revision tightens the rules in place. The delegation fixture and runnable pilot still live with the tests. The parent now loads four short role choices and the applicable contract, without loading the pilot's worked example as part of every brief. File sizes measure input text. They do not predict whole-session tokens or elapsed time. [Loading experiment](rule-loading-research.md) · [Subagent pilot](../tests/test_subagents.py)

The existing fixture suite exercises all twelve routes. For the new role boundaries, use a pair of release notices that name a desktop build and leave mobile unresolved. The Researcher should cite both notices and identify the missing mobile evidence. Give a Verifier the retry fixture and require its CLI result on that copy. An Advisor given only a specification can assess the claim but cannot certify deployed behavior. In all three cases inspect tool results, candidate integrity and the returned answer. These checks exercise individual assignments. A real multi-agent release also depends on the parent selecting the right role and using its evidence.
