<div align="center">

<img src="assets/banner.webp" alt="Maestro Open — it reads what you already have and adapts to it" width="820">

# Maestro Open

**It reads the AI setup you already have, and adapts to it.**

[![License: MIT](https://img.shields.io/badge/License-MIT-0E8A16.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-1D76DB.svg)](https://www.python.org/)
[![Dependencies: zero](https://img.shields.io/badge/Dependencies-zero-5319E7.svg)](#why-zero-dependencies)
[![Status: work in progress](https://img.shields.io/badge/Status-work%20in%20progress-FBCA04.svg)](#project-status)

[Português](README.md) · **English** · [Español](README.es.md)

[What it is](#what-it-is) · [How it works](#how-it-works) · [Install](#install) · [What it does not do](#what-it-does-not-do) · [Contributing](CONTRIBUTING.md)

</div>

---

## What it is

Every "awesome prompts" repository tells you **what to install**.

Maestro Open does the opposite: **it reads what you already have** — your skills, your
commands, your agents, your MCP servers, your rule files — and shapes its own behaviour
around your setup.

You don't adapt your way of working to the tool. The tool discovers yours.

## How it works

Three pieces, and that's all:

```
   census  ─────────►  registry  ─────────►  adapters
   reads what          the portrait of       write the format
   is on your box      your environment      each AI understands
                            │
                            ▼
                          routes
                    an editable map:
                  request → the right skill
```

| Piece | What it does |
|---|---|
| **Census** | scans the machine and builds the portrait: skills, commands, agents, MCPs, rule files |
| **Registry** | that portrait, kept **on your machine only** |
| **Adapters** | take the registry and write the format each AI understands |
| **Routes** | a `request → skill` map, seeded by the census and yours to edit |

### About running on several AIs

Each AI reads a different place:

| AI | Where it reads from |
|---|---|
| Claude Code | `~/.claude/skills/`, `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Cursor | `.cursor/rules/` |
| Gemini CLI / Antigravity | `GEMINI.md` |

There is no single file all four read. Maestro Open solves this with **one canonical
content plus adapters that translate** — you write once, one command generates the format
for each. It works everywhere by translation, not by magic. We'd rather tell you that on
the first screen than have you find out on your first install.

## Install

> Not yet. See [Project status](#project-status) — install lands in milestone M2.

When it's ready, it will look like this:

**Linux and macOS**
```bash
curl -fsSL https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.sh | sh
```

**Windows (PowerShell)**
```powershell
irm https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.ps1 | iex
```

Then:
```bash
maestro censo     # discovers what you have
maestro adapt     # teaches it to your AI
maestro rotas     # opens the map for you to adjust
maestro doutor    # environment report, safe to paste into an issue
```

> Commands are in Portuguese because that's the project's first language. English aliases
> are planned — see [issue #33](https://github.com/EzLeone-py/maestro-open/issues/33).

## What it does not do

This section exists because vague promises are what disappoint people most in free
projects.

- **It sends nothing over the network.** The census makes no requests. No telemetry, no
  "install ping", no user counter. If that ever changes, it will be opt-in and you will
  have to turn it on.
- **It never uploads your registry.** It lives in `~/.maestro-open/` and stays there.
- **It does not replace your AI.** It sets the table; your AI still does the work.
- **It does not install skills for you.** It discovers the ones you already have.
  Installing stays your call.
- **It does not guess.** Routes are a file you read and edit. When it gets one wrong, you
  fix it and it gets it right from then on.

## Why zero dependencies

Maestro Open uses **only the Python standard library**.

Every third-party `pip install` is one more reason for the install to fail on somebody's
machine — incompatible version, blocked network, forgotten virtualenv. An install that
fails silently kills a free project before it gets a chance. It costs us more code, and
it's the right side to pay on.

## Project status

This repository has been **public since the first commit**, so what you're looking at is
a real beginning, not a launch.

| Milestone | What it is | State |
|---|---|---|
| **M1** | foundation: license, docs, standards | done |
| **M2** | the brain: census, registry, routes, installers | in progress |
| **M3** | adapters for the 4 AIs | to do |
| **M4** | gates: CI on 3 systems, tests, security | to do |
| **M5** | free course and landing page | to do |

All the work is open in [issues](https://github.com/EzLeone-py/maestro-open/issues). Every
task carries a written "done when" criterion.

## Privacy

The census reads local configuration — and local configuration contains paths with your
username, project names and sometimes client names. We take that seriously:

- The registry **never leaves your machine**.
- The `.gitignore` blocks the registry **before it exists**, so you can't commit it by
  accident into a repository of yours.
- `maestro redigir` replaces paths, username, e-mail and names with `<redacted>` — use it
  before pasting a registry into an issue.
- No example in this repository uses anyone's real data.

Details in [SECURITY.md](SECURITY.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). The short version:

1. Every task starts as an **issue**.
2. The PR **references the issue** (`Closes #12`).
3. The gates must be green.

If you contribute using an AI agent, it will find the same rules in
[`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) — they were written for that.

Looking for a place to start? Issues labelled
[`boa-primeira-issue`](https://github.com/EzLeone-py/maestro-open/labels/boa-primeira-issue)
(good first issue).

> Contributing docs are in Portuguese for now. Issues and pull requests in English are
> very welcome.

## License and credits

[MIT](LICENSE). Credits and third-party material in [NOTICE](NOTICE).
