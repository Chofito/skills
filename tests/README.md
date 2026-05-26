# Tests And Evals

Tests in this repo are manual. Agents should not run them autonomously.

## Structural Validation

Run this from the repo root:

```bash
python3 scripts/validate-skills.py
```

The validator checks skill frontmatter, naming, duplicate names, MIT license
metadata, plugin JSON manifests, Codex metadata presence, and eval definitions.

## Skill Evals

Each skill keeps eval definitions in:

```text
skills/<skill-name>/evals/evals.json
```

Start with at least 3 realistic prompts:
- a direct trigger;
- a Spanish or bilingual trigger when relevant;
- an edge case or near miss.

For quality comparisons, run each eval twice in clean sessions:
- with the skill loaded;
- without the skill, or with the previous skill version.

Save generated outputs outside tracked source, for example:

```text
eval-results/<skill-name>/iteration-1/<eval-id>/with_skill/
eval-results/<skill-name>/iteration-1/<eval-id>/without_skill/
```

The repo `.gitignore` excludes common eval result paths.
