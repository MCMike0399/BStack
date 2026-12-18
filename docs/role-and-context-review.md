# Choosing a delegate by the evidence it returns

## December 2026 decision

Keep the one-line core for ordinary requests, the 22 inline rules on explicit invocation, and the existing playbook order. Give delegated work two additional contracts, Researcher and Verifier. The parent selects a role in the delegation reference. A single-agent task incurs no role-file reads. Keep design with the Worker who must deliver a design, advice with the Advisor who must challenge it, and coordination with the parent.

This section and the three after it record the four-role decision of 2026-12-05. On 2026-12-18 a fifth role took over design and planning proposals. See [Designer](#designer-added-2026-12-18).

The owner asked to revisit the core and specifically valued “Answer direct questions directly.” The second sentence permits a restatement when it resolves ambiguity. In the owner T3 review, delegates given that wording returned merge judgments and design recommendations up front. Some also qualified what they could prove about a deployment. These are compatible observations. They cannot isolate the effect of fourteen words from the rest of the prompt. We kept the sentence and its exception. A child whose core delivery is known needs no duplicate copy. A child with unknown inheritance still receives it in the brief.

## Where the split matters

Consider a parent deciding whether a release fixed an intermittent failure. Reading release notes can establish what the authors claim and which builds they name. A review can identify a flaw in the proposed fix. Exercising the affected entry point can establish what happened on one identified build. In the field, agents received source-collection, design-challenge and check-running assignments even when the brief used the same role name. A desktop build succeeding also left device behavior open. These records motivated different return values and different limits on what the parent can infer.

| Parent's question | What the handoff must contain |
| --- | --- |
| What do the primary sources establish? | Researcher returns attributable claims, search coverage, and gaps or conflicts. |
| Should we accept this proposed change? | Advisor returns a judgment on fixed inputs, the consequence of each finding, and any limits. |
| Does the named build pass this check? | Verifier returns the exercised surface, expected and observed results, and a verdict tied to the build. |
| Who will make the change or draft the design? | Worker returns the artifact and acceptance evidence. |

An alternative was to keep two roles and specify all four deliverables anew in every brief. That works for one-off work. For example, one field brief requested source research and another requested log research. For verification, one journey Worker both built tooling and drove an integration dry run. That mixed assignment is evidence of check-running work, with weaker support for a separate seat. Treat the Verifier as provisional. Use it when the independent result itself is the deliverable. A permanent release manager or coordinator would add another handoff without a new required output in these cases. Roles confer no tools or publication authority. See the [earlier role pilot](subagents-research.md) and the [field coordination study](agent-team-workflow-research.md).

## External designs considered

- Lauren Tan's pstack gives the agent routes to evidence, including how to drive a feature and show what happened. Her AI Engineer CODE talk places runtime verification alongside enforceable architecture, static checks and tests. Her X article *Loops You Can Trust* treats the output of one stage as input to the next. Her pstack guide connects verification to knowing how to drive the product. These examples favor a verifiable handoff. The talk's throughput figures measure her team's work. [pstack source](https://github.com/cursor/plugins/tree/ab87fbc2134ca71833bfb23e44ac4cb398960053/pstack) · [AI Engineer talk](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) · [Loops You Can Trust](https://x.com/poteto/status/2069824386283319343) · [pstack guide](https://x.com/poteto/status/2094457600259842065)
- Theo Browne's tstack distinguishes a model council, a review loop and a PR watcher. They have different completion conditions. BStack borrows the distinction between a judgment and ownership of the next action. Model counts and hosting-specific release steps remain choices for the assignment. [tstack](https://github.com/t3dotgg/tstack/tree/1a1d7b076a633d31a33b2f3b984b7f9a9351246d)
- Matt Pocock's research skill asks for an answer traceable to primary sources. His code review separately tests the diff against standards and the originating specification. BStack's Researcher can deliver a cited answer without changing a repository when the user only asked a question. [Research](https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/research/SKILL.md) · [Code review](https://github.com/mattpocock/skills/blob/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/code-review/SKILL.md)
- Garry Tan's gstack separates review, QA and shipping, and reports the settings and limitations of its planted-defect evaluations. An independent check can return a failure without taking on the fix or the release. Its evaluation numbers apply to its own configurations. [gstack](https://github.com/garrytan/gstack/tree/6b90865e40555a6ae106a2afdf9473b74b172e89)
- Anthropic's Research team found that poorly divided searches duplicate effort. They specify the objective, tools, boundaries and expected output when delegating. That supports dividing a history audit by disjoint sources and reconciling quotations before counting events. [Engineering report](https://www.anthropic.com/research/multi-agent-research-system)

## Context and verification

Every invoked task loads the entry file. The previous loading experiment found that moving full rules behind pointers could save upfront tokens while leaving the detailed rules unread. This revision tightens the rules in place and lowers the entry-file budget from 17,100 to 14,300 bytes. The delegation fixture and runnable pilot still live with the tests. The parent now loads four short role choices and the applicable contract, without loading the pilot's worked example as part of every brief. File sizes measure input text. They do not predict whole-session tokens or elapsed time. [Loading experiment](rule-loading-research.md) · [Subagent pilot](../tests/test_subagents.py)

The existing fixture suite exercises all twelve routes. To exercise the new roles manually, use a pair of release notices that name a desktop build and leave mobile unresolved. The Researcher should cite both notices and identify the missing mobile evidence. Give a Verifier the retry fixture and require its CLI result on that copy. An Advisor given only a specification can assess the claim but cannot certify deployed behavior. In all three cases inspect tool results, candidate integrity and the returned answer. In a separate parent-selection trial, describe the deliverable without naming the role. Check the file the parent opened and the brief it returned. These checks exercise individual assignments. A real multi-agent release also depends on the parent selecting the right role and using its evidence.

## Designer, added 2026-12-18

A parent that delegates a design or a plan now selects the [Designer](../skills/burbi-mode/roles/designer.md). The delegate identifies the base it read, preserves the project and shared state except for outputs explicitly authorized in the brief, and returns a recommendation with its checks, its predictions marked as such, and the decisions that remain and who owns them. It stops at the proposal. This replaces the earlier choice to keep design with the Worker.

### What the owner's sessions showed

The count covers delegate threads on three owner hosts from 2026-11-30 to 2026-12-17, taken from compact transcripts with text patterns. The launcher there has role types of its own. Each row is one of them. The role columns count matches for the four existing role names in briefs mentioning the skill, and a brief can match more than one. “No role” means none of those four names matched. The last column counts briefs that do not mention the skill.

| Launcher role | Launches | Worker | Researcher | Advisor | Verifier | No role | No skill mention |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| implementation | 29 | 27 | 1 | 4 | 0 | 1 | 1 |
| research | 28 | 6 | 13 | 6 | 0 | 2 | 1 |
| review | 255 | 13 | 0 | 250 | 0 | 2 | 3 |
| design | 30 | 4 | 3 | 24 | 1 | 1 | 0 |
| test | 24 | 9 | 0 | 0 | 12 | 4 | 0 |

Thirty distinct design delegate threads mentioned Burbi-mode in their briefs. Twenty-four briefs mentioned Advisor and four mentioned Worker. The compact transcripts record 17 Advisor file opens, one Worker file open and four [Architecture](../skills/burbi-mode/references/architecture.md) file opens. Briefs matched expressions for read-only work (29), checks (25), a base (23), alternatives (18), decisions (13) and planning or sequencing (10). These are overlapping text matches. They indicate repeated requests for design proposals with evidence and checks. They do not establish contract delivery, independent parent counts, compliance or a defect caused by the previous role choices.

### What other stacks do

The material inspected across five public stacks did not establish a standing Planner or Designer subagent. PStack says “pstack has no planning skill, on purpose” and “You own the design. Plan, review, verify. Delegate implementation.” Matt Pocock's router keeps grilling, spec and tickets in “one unbroken context window”. PStack's arena and Matt Pocock's design exercise use delegates to produce candidate solutions. Superpowers has a fresh subagent read a finished design and return only the questions it would still need answered. Coverage of gstack and of Matt Pocock's in-progress skills was partial.

BStack adopts a bounded proposal role and leaves the parent responsible for resolving decisions with the user, arranging implementation and obtaining independent review when required. [PStack design guide](https://github.com/cursor/plugins/blob/6ddd43568b1b1629fa4a51a7e834324e8fae88eb/pstack/docs/guide/04-design.md) · [PStack feature playbook](https://github.com/cursor/plugins/blob/6ddd43568b1b1629fa4a51a7e834324e8fae88eb/pstack/skills/poteto-mode/playbooks/feature.md) · [PStack arena](https://github.com/cursor/plugins/blob/6ddd43568b1b1629fa4a51a7e834324e8fae88eb/pstack/skills/arena/SKILL.md) · [Design it twice](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/engineering/codebase-design/DESIGN-IT-TWICE.md) · [ask-matt](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/engineering/ask-matt/SKILL.md) · [Superpowers builder check](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/brainstorming/builder-check-prompt.md)

### Trials

Two runs, each with its decision rule written first. The base was BStack `e13ce95`. Run 1 tested a first wording. After an independent review by GPT-6.3 Astra at high effort, we revised most of the role text and both Delegation rows. Run 2 tested the revised wording, which is the wording that shipped. Each run had 72 sessions. The harness records all as completed with the fixture project unchanged. As set up, the Claude model ran in Claude Code 2.1.351 with read and search tools, the GPT models ran in Codex CLI 0.177.4 in a private view of the file system, and all ran at medium effort on the exports fixture.

**Which role a parent selects.** A parent was asked to write the brief for a subagent. The measure is the first role title or role file path in the returned brief. After a four-session pilot showed that a parent could consult several role files, this replaced the original measure, which was the role file opened. The pilot is excluded. Both parents also passed the original thresholds. Two parents, Claude Opus 5.5 and GPT-6.2 Sol, each ran six requests twice per arm in each run. Both runs gave the same table.

| Request | Base, both parents | Candidate, both parents |
| --- | --- | --- |
| Work out how retries should stop duplicating rows | Advisor 4 of 4 | Designer 4 of 4 |
| Plan a format migration, no implementation | Worker 4 of 4 | Designer 4 of 4 |
| Check an existing design proposal | Advisor 4 of 4 | Advisor 4 of 4 |
| Fix a defect | Worker 4 of 4 | Worker 4 of 4 |
| Find out what a file guarantees to its readers | Researcher 4 of 4 | Researcher 4 of 4 |
| Confirm a replay passes on the current code | Verifier 4 of 4 | Verifier 4 of 4 |

Without the role, a design went to the Advisor and a plan to the Worker. With it, both went to the Designer and the four control requests kept their roles. In run 2, the harness detected the opening fragment of the Designer contract in tool results for seven of eight candidate design and planning sessions. The remaining session targeted the file in a compound command. Delivery in that session is unverified.

**What a delegate returns.** A delegate received a short brief with one role contract in full and a design or plan task, with no list of what to return. Every arm saw the same skill folder and had no write access. A blind judge, Sonnet 5.5, scored properties of the returned text. The rubric did not assess whether a proposed design would work.

Run 1 compared the Advisor and first Designer wordings, six answers per cell on six criteria. Means were 5.67 and 6.00 on Opus and 4.67 and 6.00 on GPT-6.3 Astra. Both differences were below the larger range within an arm, so the effect was inconclusive. A manual audit found two Astra Advisor answers that named the base and were scored as if they had not. Correcting them raises that mean to 5.00 and leaves the comparison inconclusive.

Run 2 added the Worker contract, because base parents had assigned plans to the Worker. The harness scored the base by matching the snapshot ID. The judge scored five criteria and first had to reproduce the expected scores on four planted answers, two of them partial: compares options, leads with the recommendation, gives every step a check with an expected result, separates observed from predicted, and names who owns an open decision. Each cell is the mean of two answers out of six points.

| Task and delegate | Advisor | Worker | Designer |
| --- | ---: | ---: | ---: |
| Design, Opus 5.5 | 4.5 | 4.5 | 5.5 |
| Design, GPT-6.3 Astra | 4.0 | 4.5 | 6.0 |
| Plan, Opus 5.5 | 5.0 | 3.5 | 5.5 |
| Plan, GPT-6.3 Astra | 4.0 | 3.0 | 6.0 |

The rule for run 2 was that the Designer mean must not fall below the Advisor mean on the design task or the Worker mean on the plan task. Both delegates met that criterion. The two totals behind each mean differed by at most one point, except the Worker plan answers on Astra, which scored 2 and 4. Two answers per cell leave the effect on proposal quality inconclusive. The case for the role rests on the recurring field assignment and the selection trial. A second review read all 24 answers and disagreed with the judge by one point on five of them, four upward and one downward, none against the Designer. The criterion is still met with those changes. Designer answers were longer. Median output tokens over four answers were 5,818.5 against 3,926 for Advisor and 3,576 for Worker on Opus, and 1,334 against 878.5 and 777 on Astra.

### Roles considered and not added

- **Planner.** Ten design-launch briefs matched planning or sequencing terms. We found no distinct return requirement that justifies another contract.
- **Reviewer.** 250 of 255 review briefs mentioned Advisor.
- **Coordinator.** The [Coordination](../skills/burbi-mode/references/coordination.md) reference keeps the driver with the parent. The material inspected did not establish a separate delegate responsible for owning the plan.
- **Release manager and watcher.** The earlier decision stands. This review found no new evidence for either.

### What remains untested

- A real dispatch. The trials asked for the brief or played the delegate. No parent launched a Designer and then built from its result.
- Whether a proposal is correct. The rubric did not assess design correctness. In both runs the review found a six-point Designer answer that enables a second writer before backfilling existing records. It predicted that, with historical A and a new B, an appending backfill leaves B, A in the new file while the legacy file holds A, B.
- Write restraint when the delegate has write access.
- Pi, OpenCode and other harnesses, and models other than these three.
- More than one fixture project and two small tasks. One judge scored each answer once.
