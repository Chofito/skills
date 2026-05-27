# Using This Repo as a Template

Fork this repo, then update the following before adding your own skills.

## Required Customizations

### Plugin Manifests

`.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`:

| Field | Replace with |
|---|---|
| `name` | Your repo/plugin identifier (kebab-case) |
| `description` | What your skill collection does |
| `author.name` | Your name |
| `homepage` | Your repo URL |
| `repository` | Your repo URL |
| `interface.developerName` | Your name |
| `interface.websiteURL` | Your repo URL |

### README

Replace the Skill Catalog table with your own skills as you add them.

### LICENSE

Update year and name if needed, or swap for a different license.

## What to Keep As-Is

- `scripts/validate-skills.py` — portable, no changes needed
- `templates/skill/` — canonical template for new skills
- `.github/workflows/validate.yml` — works without modification
- `.gitignore` — correct for eval artifacts and workspaces
- `CONTRIBUTING.md` — generic authoring rules

## Adding Skills

```bash
cp -R templates/skill skills/my-skill-name
# Edit skills/my-skill-name/SKILL.md, agents/openai.yaml, evals/evals.json
python3 scripts/validate-skills.py
```

## Spec Reference

This repo follows the [Agent Skills specification](https://agentskills.io/specification).
The `agents/openai.yaml` and `evals/` conventions are project-level extensions,
not spec requirements — they are safe to omit when distributing skills to
clients that only read `SKILL.md`.
