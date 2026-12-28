# AGENTS.md

This repo is one Agent Skill, `skills/kvmap/`, and one subagent, `agents/kvmap-navigator.md`. kwav uses them for `/kwav map`.

- Everything in the skill is English. Docs come in pairs: `README.md` (English) and `README.id.md` (Indonesian).
- Graphify is the engine. Call its command, never copy its code. `scripts/map.py` reads `graph.json`; if a new Graphify version changes that format, change the script and the pinned version in `check.yml`.
- Keep it read-only and local: always `--code-only` and `--out` outside the project.
- If the summary format changes, check "Map delegation" in kwav's `SKILL.md`.
- Run `python test/test_map.py` after every change. It needs `graphify` on PATH.
- No em dash, en dash, ellipsis character, or curly quotes anywhere (CI fails on them).
- User-visible changes go under `## Unreleased` in `CHANGELOG.md`. Keep the version in `SKILL.md` and `.claude-plugin/plugin.json` the same.

## Releases

Only when asked.

1. Bump the version in `skills/kvmap/SKILL.md` and `.claude-plugin/plugin.json`.
2. Rename `## Unreleased` in `CHANGELOG.md` to `## kvmap (Karsa Wave Map) X.Y.Z · YYYY-MM-DD`.
3. Commit `Release X.Y.Z`, tag `vX.Y.Z`, push both.
