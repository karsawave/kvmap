# kvmap

[![check](https://github.com/karsawave/kvmap/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvmap/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvmap)](https://github.com/karsawave/kvmap/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [Bahasa Indonesia](README.id.md)

kvmap (Karsa Wave Map) shows what a fix can touch. Give it a function, a file, or a finding ID from a [kwav](https://github.com/karsawave/kwav) report, and it lists the code that uses it and the tests that reach it.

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
/kwav map                 the most used code
/kwav map SEC-13          what the fix for a finding can touch
/kwav map src/api         users of a folder, file, or symbol
```

`/kvmap` works too, and so do plain questions: "what breaks if I change total()?" The script also runs on its own:

```
python -I skills/kvmap/scripts/map.py <project> [--impact TARGET ...] [--depth N]
```

## Limits

- Code only. Documents and images are not mapped.
- Calls through routes, templates, dependency injection, or strings can be missing, so zero users does not mean unused.
- Graphify misses some PHP includes and top-level calls. kvmap lists files that only name the target separately, to check by hand.
- Links marked "(inferred)" are Graphify's guess, not an explicit reference in the code.

## Credits

The graph, and the split between extracted and inferred links, come from [Graphify](https://github.com/Graphify-Labs/graphify). kvmap runs it as a separate command and contains none of its code. For questions about documents, or an interactive graph, use Graphify itself.

## License

[MIT](LICENSE)
