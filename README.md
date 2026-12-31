# kvmap

[![check](https://github.com/karsawave/kvmap/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvmap/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvmap)](https://github.com/karsawave/kvmap/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [Bahasa Indonesia](README.id.md)

kvmap (Karsa Wave Map) shows what a fix can touch. Give it a function, a file, or a finding ID from an audit report ([kwav](https://github.com/karsawave/kwav) or any other tool), and it lists the code that uses it and the tests that reach it.

It is read-only and local. [Graphify](https://github.com/Graphify-Labs/graphify) parses the code on your machine, without an LLM, and the map is kept in `~/.cache/kvmap/`, outside your project.

## What it looks like

```
Map: 29 files, 535 symbols, 951 dependencies

wajib_lolos: skills/kvidi/scripts/gate.py:823
Used by 18 symbols in 5 files, within 2 steps
- skills/kvidi/scripts/package.py:84 teks()
- skills/kvidi/scripts/render.py:317 susun()
- 16 more
Tests that reach it: found in the text: test_render.py, test_tts.py
Next step: run those tests after the change.
```

## Install

1. Install the engine: `uv tool install graphifyy` (or `pipx install graphifyy`).
2. In Claude Code, install the skill with the `kvmap-navigator` subagent:

```
/plugin marketplace add karsawave/kvmap
/plugin install kvmap@kvmap
```

From a clone, copy `skills/kvmap` to `~/.claude/skills/` and `agents/kvmap-navigator.md` to `~/.claude/agents/`. Needs Python 3.9 or newer.

## Usage

```
/kvmap                 the most used code
/kvmap SEC-13          what the fix for a finding can touch
/kvmap src/api         users of a folder, file, or symbol
```

Plain questions work too: "what breaks if I change total()?" kwav is not required. With it installed, `/kwav map` does the same, and any other agent or skill can start the `kvmap-navigator` subagent. The script also runs on its own:

```
python -I skills/kvmap/scripts/map.py <project> [--impact TARGET ...] [--depth N] [--ignore FOLDER ...]
```

## Limits

- Code only. Documents and images are not mapped.
- Calls through routes, templates, dependency injection, or strings can be missing, so zero users does not mean unused.
- Graphify misses some PHP includes and top-level calls. kvmap lists files that only name the target separately, to check by hand.
- Links marked "(inferred)" are Graphify's guess, not an explicit reference in the code.

## Related skills

kvmap works on its own. These skills from the same family are optional, and each has its own repo:

| Skill | Use it for |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Audit a whole project or one area, and save a report |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict on a change before a merge or deploy |
| [kvemo](https://github.com/karsawave/kvemo) | History of audit findings: open, fixed, back again |
| [GuShot](https://github.com/karsawave/gushot) | Screenshots for user guides |
| [kvidi](https://github.com/karsawave/kvidi) | Videos, app demos, and tutorials |
| [kvarti](https://github.com/karsawave/kvarti) | Articles for a blog or website, with SEO and GEO metadata |

## Credits

The graph, and the split between extracted and inferred links, come from [Graphify](https://github.com/Graphify-Labs/graphify). kvmap runs it as a separate command and contains none of its code. For questions about documents, or an interactive graph, use Graphify itself.

## Contributing

Read [AGENTS.md](AGENTS.md) for the working rules and test commands. Bugs and ideas go in [issues](https://github.com/karsawave/kvmap/issues/new/choose). Changes per version: [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
