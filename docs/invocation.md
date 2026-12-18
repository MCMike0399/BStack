# Loading Burbi-mode by name

## December 2026 decision

A request that names Burbi-mode loads it. The owner approved this on 2026-12-18 after the runs below. It replaces the earlier setting, under which only a slash command or an explicit skill mention in the harness loaded the skill.

Three files carry the decision.

- `skills/burbi-mode/SKILL.md` no longer sets `disable-model-invocation: true`. Its description reads “BStack’s engineering rules and playbooks for a coding task. Load only when the request names burbi-mode.”
- `skills/burbi-mode/agents/openai.yaml` sets `allow_implicit_invocation: true` for Codex. Before this change the policy file existed only in installed copies, with the value `false`.
- `tests/test_playbooks.py` checks both.

Burbi-mode stays opt-in. The description tells the model to leave the skill alone unless the request names it. Slash commands and `/skill:burbi-mode` in Pi work as before.

## Why the setting changed

With the skill hidden, a plain “Use burbi-mode.” at the start of a request often delivered nothing. The agent carried on without the rules and the user had no signal that the skill was missing. The table counts sessions in which the whole entry file reached the model.

| Setting | GPT-6 Luna | GPT-6.2 Sol | Sonnet 5.5 | Fable 5.2 | Opus 5.5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hidden, request says “Use burbi-mode.” | 7 of 20 | 20 of 20 | 0 of 6 | 3 of 6 | 0 of 6 |
| Listed with the new description, request says “Use burbi-mode.” | 10 of 10 | 10 of 10 | 6 of 6 | 6 of 6 | 6 of 6 |
| Listed with the new description, request never names the skill | 0 of 20 | 0 of 20 | 0 of 12 | 0 of 12 | 0 of 12 |

Sol and Fable reached the hidden skill only by searching the disk for it.

## How the runs were made

The runs took place on 2026-12-17 and 2026-12-18. The hidden row used BStack `ce19527` unchanged. The listed rows changed only its description, flag and policy file. The same release rewords rule 14, Delegation step 2 and Handoff step 3 from field records, and those edits were not part of these runs. The GPT models ran in Codex CLI 0.177.4 at medium effort. Each session had its own Codex home, kept outside the project folder, with the skill installed in it. The Claude models ran in Claude Code 2.1.351, which received the skill through a plugin directory. Requests came from the routing cases and from developer sessions. Every arm used the same requests in a seeded order.

Limits were set before each run: at least 18 of 20 Codex sessions deliver the entry file when the request names the skill, and at most 1 of 20 sessions per model targets the skill folder when the request does not.

- **Named requests.** Codex met the limit with 20 of 20. In all 18 Claude sessions the model went on to read a playbook.
- **Unnamed requests in Codex.** Luna never touched the skill folder. Sol sat at the limit: 1 of 20 sessions read the first 22 lines of the entry file, on a request about a subject the test project lacks. Sol also listed file names under the Codex skills folder in 7 of 20 sessions, mostly looking for other skills.
- **Unnamed requests in Claude Code.** No session called the Skill tool or named the entry file in a tool call.
- **Requests that mention the skill without asking for it.** Four requests, such as “Don’t use burbi-mode for this one”, ran twice on each Claude model. None of the 24 sessions loaded the skill.

For the Claude models, a session counts as delivered only when the first and last sentences of the entry file appear in the text the model was sent. An earlier probe counted the Skill tool call alone, and a review showed that this measures selection, not delivery.

The receipts are kept outside this repository.

## What remains untested

- Pi, OpenCode and other harnesses that read `disable-model-invocation`. The offline Pi test checks only how many copies of the core a request carries.
- A user-level Claude Code install. The probe served the skill under a plugin prefix.
- Codex on requests that mention the skill without asking for it.
- A delegate whose brief names the skill without a path. The [delegation reference](../skills/burbi-mode/references/delegation.md) now asks the parent to send the text or readable paths.

## Fallback

If unrequested reads become a cost in Codex, set `allow_implicit_invocation: false` in the policy file and leave `SKILL.md` as it is. Luna then misses plain mentions again, as in the first row of the table.
