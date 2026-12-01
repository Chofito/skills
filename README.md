# Personal Agent Skills

Personal Agent Skills template and skill collection for Claude and Codex.

This repo uses `skills/` as the canonical source for skills, following the
plugin-style layout used by public skill collections. Each skill still follows
the Agent Skills format internally: a directory with `SKILL.md`, optional
`references/`, optional `scripts/`, optional `assets/`, and local evals.

## Skill Catalog

| Skill | Use when... |
| --- | --- |
| `brainstorming` | Exploring options, tradeoffs, and Markdown design briefs before choosing an approach. |
| `commit-message` | Writing paste-ready Conventional Commit messages from a diff or change summary. |
| `council` | Getting a review or feedback from a configurable council of models (T3 account, model and effort per member). |
| `development-premortem` | Stress-testing technical plans before build, deploy, migration, or rollout. |
| `product-premortem` | Stress-testing product, launch, pricing, positioning, or strategy decisions. |

## Repository Layout

```text
skills/                 Canonical skill source
templates/skill/        Minimal template for new skills
scripts/                Repo maintenance scripts
tests/                  Manual validation and eval guidance
.claude-plugin/         Claude plugin metadata
.codex-plugin/          Codex plugin metadata
```

Skill directories may include:

```text
SKILL.md                Required skill metadata and instructions
agents/openai.yaml      Codex UI and invocation metadata
evals/evals.json        Manual eval definitions
references/             Optional context loaded on demand
scripts/                Optional skill-specific executable helpers
assets/                 Optional files used in outputs
```

## Installation

### Claude Plugin

Install this repo as a local Claude plugin or marketplace source using the
metadata in `.claude-plugin/`.

For a local marketplace-style install, point Claude at this repo path and then
install the `personal-skills` plugin.

### Codex Plugin

Codex plugin metadata lives in `.codex-plugin/plugin.json` and points to
`./skills/`.

Codex-style clients that scan `.agents/skills/` can still use this repo by
copying or syncing selected skill directories from `skills/` into the target
`.agents/skills/` directory. Do not edit duplicate copies as the source of
truth; edit `skills/` first.

### Manual Skill Copy

Copy a single skill directory into the client-specific skill folder:

```bash
cp -R skills/commit-message ~/.claude/skills/commit-message
cp -R skills/commit-message ~/.agents/skills/commit-message
```

## Creating A Skill

Start from the template:

```bash
cp -R templates/skill skills/my-new-skill
```

Then update:

- `skills/my-new-skill/SKILL.md`
- `skills/my-new-skill/agents/openai.yaml`
- `skills/my-new-skill/evals/evals.json`
- this README catalog

Keep `SKILL.md` concise. Move detailed domain material to `references/`, static
output files to `assets/`, and deterministic reusable commands to
skill-specific `scripts/` only when they are genuinely useful.

## Validation

Tests are run manually by the user.

```bash
python3 scripts/validate-skills.py
```

See `tests/README.md` for eval workflow guidance.

## Using As Template

See `TEMPLATE.md` for a checklist of files to update when forking this repo
as a starting point for a new skills collection.

## Credits

`council` is adapted from the
[`council` skill](https://github.com/t3dotgg/tstack/blob/main/skills/council/SKILL.md)
in [t3dotgg/tstack](https://github.com/t3dotgg/tstack) by Theo
([@t3dotgg](https://github.com/t3dotgg)), released under the MIT License. This
version replaces the fixed council with a user-configurable table of members
(T3 account, model and effort) and keeps going when a member is unavailable.
All credit for the original workflow goes to its author.

## License

MIT. See `LICENSE`.
