# Security

[Português](SECURITY.md) · **English** · [Español](SECURITY.es.md)

## Reporting a vulnerability

**Don't open a public issue.**

Use the [Security tab](https://github.com/EzLeone-py/maestro-open/security/advisories/new)
to file a private advisory.

You get an answer within **5 days**. If confirmed, we agree the disclosure date with you,
and credit goes in `NOTICE` unless you prefer to stay anonymous.

## What this project reads from your machine

The census has to read local configuration to work. Concretely:

| Where | What |
|---|---|
| `~/.claude/skills/`, `agents/`, `commands/` | names and descriptions of your skills |
| MCP configuration | server **names only** |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/` | the rules you already wrote |

That usually contains **a path with your username, project names and sometimes client
names**. It's sensitive data and we treat it as such.

## What it does not do

- **No network requests.** None. No telemetry, no version check, no install counter.
- **It doesn't read the contents of your project files.** Only tool configuration.
- **It doesn't read `.env` or credential files.** If it finds one, it ignores it and
  doesn't even record the name.
- **It never sends your registry anywhere.** It lives in `~/.maestro-open/`.

## The barriers

1. `.gitignore` blocks the registry **before the file exists**, so you can't commit it by
   accident into a repository of your own.
2. `maestro redigir` replaces paths, username, e-mail and names with `<redacted>`. Use it
   before pasting a registry into an issue or a forum.
3. CI runs a secret scanner on **every PR**. A key, token or personal path in the diff
   fails the merge automatically.
4. No example in this repository uses anyone's real data.

## What redaction does not promise

It removes what shows up in **paths, configuration and error output** — which is where
leaks actually come from. It does **not** guess proper nouns in the middle of free text.
Safely redacting free text is an open problem, and promising it would be a lie. Read
before you paste.

## If you already committed a registry by accident

It happens. In this order:

1. **Treat everything in it as leaked.** If there was a key, revoke it now — before
   anything else.
2. Remove the file from history (`git filter-repo` or BFG). Deleting it in a new commit is
   not enough: the content stays in the history.
3. Force push and tell anyone who cloned.

## Supported versions

Before v1.0, only `main` gets security fixes.
