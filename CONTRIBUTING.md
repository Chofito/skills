# Contributing

This repo is a personal Agent Skills template. Contributions should keep the
skills portable across Claude and Codex while staying close to the [Agent Skills
spec](https://agentskills.io/specification).

## Contribution Flow

1. Create or update a skill under `skills/<skill-name>/`.
2. Keep `SKILL.md` as the source of instructions.
3. Add `agents/openai.yaml` for Codex metadata.
4. Add or update `evals/evals.json`.
5. Update the skill catalog in `README.md`.
6. Ask the user to run the documented validation command.

Do not run tests autonomously. The user runs validation and evals.

## Skill Authoring Rules

Every skill must have:

- `SKILL.md` at the skill root;
- `name` matching the parent folder;
- `description` that explains what the skill does and when to use it;
- `license: MIT`;
- `metadata.version`.

Names must be lowercase kebab-case, must not start or end with a hyphen, and
must not contain consecutive hyphens.

Use this frontmatter shape:

```markdown
---
name: my-skill
description: >
  Use this skill when the user asks to "specific trigger phrase" or needs the
  workflow this skill defines.
license: MIT
metadata:
  version: "0.1.0"
---
```

Add `compatibility` only when the skill has real environment requirements, such
as a specific client, system package, runtime, MCP server, or network access.

## Description Quality

The description is loaded before the skill body, so it controls activation.

Good descriptions:

- start with "Use this skill when...";
- include realistic trigger phrases in English and Spanish when relevant;
- mention the outcome, not just the technology;
- stay under 1024 characters;
- avoid broad claims like "use for backend work."

## Progressive Disclosure

Keep `SKILL.md` concise and procedural. The agent will read the whole file when
the skill activates.

Use optional folders intentionally:

- `references/` for detailed docs, schemas, policies, examples, or domain notes;
- `assets/` for templates, images, icons, fixtures, or output resources;
- `scripts/` for deterministic reusable commands that are easier to run than
  rewrite.

`scripts/` is optional in the Agent Skills spec. Do not add a skill-level
`scripts/` folder unless that skill needs executable helpers.

## Spec vs Repo Extensions

The Agent Skills spec requires only `SKILL.md` with `name` and `description`
frontmatter. Everything else in this repo is a project-level convention, not
a spec requirement:

- `agents/openai.yaml` — Codex platform metadata
- `evals/evals.json` — manual eval definitions
- `.claude-plugin/`, `.codex-plugin/` — platform plugin manifests
- `scripts/validate-skills.py` — local structural validation

These extensions are optional when copying skills to other clients.

## Tests And Evals

Each skill should include `evals/evals.json` with at least 3 realistic cases:

- one direct trigger;
- one Spanish or bilingual trigger when relevant;
- one edge case or near miss.

For output quality, compare clean runs with and without the skill, or compare
the new skill against the previous version. Store generated results outside
tracked source, such as `eval-results/`.

Manual structural validation:

```bash
python3 scripts/validate-skills.py
```

## PR Checklist

- [ ] `SKILL.md` follows the Agent Skills frontmatter rules.
- [ ] Skill name matches the folder name.
- [ ] `license: MIT` is present.
- [ ] `agents/openai.yaml` exists and names the skill in `default_prompt`.
- [ ] `evals/evals.json` has realistic cases.
- [ ] README catalog is accurate.
- [ ] User-run validation passed.
