---
name: council
description: >
  Use this skill when the user says "council", "convene the council", "ask the
  council", "consejo", "pásalo por el consejo" or "que lo revise el consejo".
  Brings in a configured set of delegate models, usually to review or give
  feedback on an implementation, then summarizes their findings and scores and
  iterates until they are satisfied.
license: MIT
metadata:
  version: "0.1.0"
---

# Council

## Council members

This is the user's default council. Use exactly these members, unless the
user's request names other members for this run; then use those instead.

| Member | T3 account | Model | Effort |
| --- | --- | --- | --- |
| Claude Opus | `claudeAgent` | `claude-opus-5-5` | high |
| Gemini Neon | `antigravity` | `gemini-4-neon` | medium |
| GPT Sol | `codex` | `gpt-6.2-sol` | high |

- **Member**: the name used in summaries and in the PR score table.
- **T3 account**: the T3 Code provider instance (`providerInstanceId`) that
  runs the delegate, for example `claudeAgent`, `claudeAgent_distelsa`,
  `codex` or `antigravity`.
- **Model**: the model id in that account.
- **Effort**: the reasoning effort. Each provider names the option
  differently (`effort`, `reasoningEffort`, `thought_level`); set whichever
  one the model lists in `orchestrator_capabilities`.

The user may name members loosely ("Opus 5.5 high, Neon medium, Sol 6.2
high"). Map each name to the closest model in `orchestrator_capabilities` and
say which ids you chose. If a name could match more than one account (for
example Opus in both `claudeAgent` and `antigravity`), prefer the account in
the table above; if it is not listed there, ask.

## Before the review

Before an audit, address outstanding PR comments, fix known issues, and run
relevant checks. Give council the updated implementation; do not defer known
fixes until reviews return. If the user wants to discard the implementation
and explore new ideas, skip fixes to code being replaced.

## Running the council

In T3 Code, call `orchestrator_capabilities` once, check that every member's
account, model and effort exist, then call `delegate_task` once per member in
parallel, with `target.providerInstanceId`, `target.model` and the effort in
`target.options`. Elsewhere (Claude Code, Codex, Antigravity without T3), use
the harness's subagent tools with each member's model; the T3 account column
does not apply there.

If an account is disabled, a model or effort is not offered, or a member
cannot be reached or fails, do not substitute another model and do not stop
the council. Run the remaining members, record `no score` for the missing one
in every round it missed, and warn the user: start your reply with a line such
as `⚠️ Council member unavailable: Gemini Neon (antigravity / gemini-4-neon) —
account disabled`, naming the member, its account and model, and the reason.
If no member is reachable, stop and report that instead.

Give each delegate the request and relevant context. For review or feedback,
keep their work read-only. Collect their responses and summarize the useful
findings, disagreements, and recommended next steps.

Do not wait idle. When a result arrives, check its findings against the code
at once and decide what to fix while the other delegates run. Do not edit
files while a delegate still reviews the same checkout. If the user's
instructions mark a delegate as non-blocking, do not wait for it; treat a
late result as feedback and do not record its score.

## Scores and rounds

For a code review, ask each delegate for a score out of 10.
Count each full review pass as one round.
A fresh review after fixes starts a new round.

If the work ends in a pull request, put the results in the PR description.
Put this section before the model and harness line at the end, with one row
per council member:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Opus | 7/10 | 9/10 |
| Gemini Neon | 8/10 | 10/10 |
| GPT Sol | 7/10 | 9/10 |
```

If a delegate gives no score or was unavailable, write `no score`. Do not
invent one. For an unavailable member, add a line under the table with the
reason, for example `Gemini Neon: unavailable in round 1 (account disabled)`.
If the PR is open, edit the description. Do not post a comment for this.
If there is no PR, put the same results in the final reply only.

## Iterating

If you agree with their recommendations, make the changes and request a fresh
review after. Continue this process until all delegates are satisfied with the
outcome.

Do not let repeated reviews result in scope creep. It is your job to fight to
keep scope limited.
