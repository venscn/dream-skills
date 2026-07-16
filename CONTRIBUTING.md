# Contributing

`dream-skills` collects focused skills that turn judgment-heavy creative work into repeatable agent workflows. Its scope is deliberately cross-domain: film and video, UI and product design, games and interactive experiences, industrial and physical-product design, branding, sound, writing, spatial work, and other creative disciplines are all welcome.

The current storyboard skill is the first published example, not a boundary for future contributions.

## Add a skill

Create one self-contained directory under `skills/<skill-name>/`. At minimum it must include:

- `SKILL.md` with valid `name` and `description` frontmatter;
- instructions that state triggers, inputs, workflow, outputs, quality gates, and limits;
- only the references, scripts, and agent metadata the skill actually needs;
- focused tests when the skill contains executable validation or transformation logic.

A proposed skill must encode a real creative decision process. A prompt collection, style adjective list, product advertisement, or unverified capability claim is not enough. State the domain, intended user, triggering situation, inputs, outputs, evidence, failure boundaries, and verification method.

Do not commit editor state, caches, credentials, generated media, or project-specific private material.

## Add its guide

Add `docs/skills/<skill-name>.md` for people evaluating the skill before installation. Explain its creative domain, purpose, representative inputs and outputs, first-use path, validation commands, and explicit non-goals. Link the guide from the root catalog and update the README domain map only when the skill is actually usable.

## Validate

Run the skill's focused checks, then inspect the repository diff:

```powershell
python -B skills/designing-ai-video-storyboards/scripts/test_validate_storyboard_package.py
git diff --check
```

New skills should add their checks to `.github/workflows/validate.yml` without weakening existing gates.

## Pull requests

Keep one skill or one focused improvement per pull request. Describe the creative problem, the workflow encoded by the skill, the evidence used to validate it, and the exact commands run.
